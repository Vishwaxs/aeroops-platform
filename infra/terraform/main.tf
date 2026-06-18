# AeroOps infrastructure skeleton: ECR + ECS Fargate (API) + RDS Postgres + ElastiCache
# Redis, deployed into an existing VPC/private subnets. `terraform validate`-clean.
#
# NOTE: For production, source DATABASE_URL/JWT_SECRET from AWS Secrets Manager or SSM
# Parameter Store and inject via the task definition's `secrets` block rather than
# plaintext `environment`. They are inlined here only to keep the skeleton self-contained.

# --- Container registries --------------------------------------------------
resource "aws_ecr_repository" "api" {
  name                 = "aeroops/api"
  image_tag_mutability = "MUTABLE"

  image_scanning_configuration {
    scan_on_push = true
  }
}

resource "aws_ecr_repository" "web" {
  name                 = "aeroops/web"
  image_tag_mutability = "MUTABLE"

  image_scanning_configuration {
    scan_on_push = true
  }
}

# --- Logging ---------------------------------------------------------------
resource "aws_cloudwatch_log_group" "api" {
  name              = "/ecs/aeroops-api-${var.environment}"
  retention_in_days = 30
}

# --- ECS cluster -----------------------------------------------------------
resource "aws_ecs_cluster" "main" {
  name = "aeroops-${var.environment}"

  setting {
    name  = "containerInsights"
    value = "enabled"
  }
}

# --- Security groups -------------------------------------------------------
resource "aws_security_group" "api" {
  name_prefix = "aeroops-api-"
  description = "AeroOps API tasks"
  vpc_id      = var.vpc_id

  ingress {
    description = "API port within the VPC"
    from_port   = 8000
    to_port     = 8000
    protocol    = "tcp"
    cidr_blocks = ["10.0.0.0/8"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_security_group" "data" {
  name_prefix = "aeroops-data-"
  description = "AeroOps datastores (Postgres, Redis)"
  vpc_id      = var.vpc_id

  ingress {
    description     = "Postgres from API"
    from_port       = 5432
    to_port         = 5432
    protocol        = "tcp"
    security_groups = [aws_security_group.api.id]
  }

  ingress {
    description     = "Redis from API"
    from_port       = 6379
    to_port         = 6379
    protocol        = "tcp"
    security_groups = [aws_security_group.api.id]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

# --- PostgreSQL (RDS) ------------------------------------------------------
resource "aws_db_subnet_group" "main" {
  name       = "aeroops-${var.environment}"
  subnet_ids = var.private_subnet_ids
}

resource "aws_db_instance" "postgres" {
  identifier             = "aeroops-${var.environment}"
  engine                 = "postgres"
  engine_version         = "16"
  instance_class         = "db.t4g.micro"
  allocated_storage      = 20
  db_name                = "aeroops"
  username               = var.db_username
  password               = var.db_password
  db_subnet_group_name   = aws_db_subnet_group.main.name
  vpc_security_group_ids = [aws_security_group.data.id]
  storage_encrypted      = true
  multi_az               = false
  skip_final_snapshot    = true
}

# --- Redis (ElastiCache) ---------------------------------------------------
resource "aws_elasticache_subnet_group" "main" {
  name       = "aeroops-${var.environment}"
  subnet_ids = var.private_subnet_ids
}

resource "aws_elasticache_cluster" "redis" {
  cluster_id           = "aeroops-${var.environment}"
  engine               = "redis"
  node_type            = "cache.t4g.micro"
  num_cache_nodes      = 1
  parameter_group_name = "default.redis7"
  port                 = 6379
  subnet_group_name    = aws_elasticache_subnet_group.main.name
  security_group_ids   = [aws_security_group.data.id]
}

# --- ECS task execution role ----------------------------------------------
resource "aws_iam_role" "ecs_execution" {
  name = "aeroops-ecs-exec-${var.environment}"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Action    = "sts:AssumeRole"
      Effect    = "Allow"
      Principal = { Service = "ecs-tasks.amazonaws.com" }
    }]
  })
}

resource "aws_iam_role_policy_attachment" "ecs_execution" {
  role       = aws_iam_role.ecs_execution.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy"
}

# --- API task definition + service ----------------------------------------
resource "aws_ecs_task_definition" "api" {
  family                   = "aeroops-api-${var.environment}"
  requires_compatibilities = ["FARGATE"]
  network_mode             = "awsvpc"
  cpu                      = "512"
  memory                   = "1024"
  execution_role_arn       = aws_iam_role.ecs_execution.arn

  container_definitions = jsonencode([
    {
      name         = "api"
      image        = var.api_image
      essential    = true
      portMappings = [{ containerPort = 8000, protocol = "tcp" }]
      environment = [
        {
          name  = "DATABASE_URL"
          value = "postgresql+psycopg://${var.db_username}:${var.db_password}@${aws_db_instance.postgres.address}:5432/aeroops"
        },
        {
          name  = "REDIS_URL"
          value = "redis://${aws_elasticache_cluster.redis.cache_nodes[0].address}:6379/0"
        },
        { name = "ENVIRONMENT", value = var.environment }
      ]
      logConfiguration = {
        logDriver = "awslogs"
        options = {
          "awslogs-group"         = aws_cloudwatch_log_group.api.name
          "awslogs-region"        = var.aws_region
          "awslogs-stream-prefix" = "api"
        }
      }
    }
  ])
}

resource "aws_ecs_service" "api" {
  name            = "aeroops-api"
  cluster         = aws_ecs_cluster.main.id
  task_definition = aws_ecs_task_definition.api.arn
  desired_count   = var.api_desired_count
  launch_type     = "FARGATE"

  network_configuration {
    subnets          = var.private_subnet_ids
    security_groups  = [aws_security_group.api.id]
    assign_public_ip = false
  }
}
