output "ecr_api_repository_url" {
  description = "ECR repository URL for the API image."
  value       = aws_ecr_repository.api.repository_url
}

output "ecr_web_repository_url" {
  description = "ECR repository URL for the web image."
  value       = aws_ecr_repository.web.repository_url
}

output "ecs_cluster_name" {
  description = "Name of the ECS cluster."
  value       = aws_ecs_cluster.main.name
}

output "rds_endpoint" {
  description = "PostgreSQL endpoint address."
  value       = aws_db_instance.postgres.address
}

output "redis_endpoint" {
  description = "Redis primary endpoint address."
  value       = aws_elasticache_cluster.redis.cache_nodes[0].address
}
