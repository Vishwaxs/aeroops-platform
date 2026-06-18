variable "aws_region" {
  type        = string
  description = "AWS region to deploy into."
  default     = "ap-south-1"
}

variable "environment" {
  type        = string
  description = "Deployment environment name (staging, production, ...)."
  default     = "staging"
}

variable "vpc_id" {
  type        = string
  description = "ID of an existing VPC to deploy the service into."
}

variable "private_subnet_ids" {
  type        = list(string)
  description = "Private subnet IDs for ECS tasks, RDS, and ElastiCache."
}

variable "db_username" {
  type        = string
  description = "PostgreSQL master username."
  default     = "aeroops"
}

variable "db_password" {
  type        = string
  description = "PostgreSQL master password. Provide via TF_VAR_db_password or a secret store."
  sensitive   = true
}

variable "api_image" {
  type        = string
  description = "Full ECR image URI (with tag) for the API container."
}

variable "api_desired_count" {
  type        = number
  description = "Number of API tasks to run."
  default     = 2
}
