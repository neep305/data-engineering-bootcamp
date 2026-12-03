variable "aws_region" {
  type        = string
  default     = "us-east-1"
  description = "AWS Deployment Region (LocalStack ignores this, us-east-1 avoids S3 LocationConstraint quirks)"
}

variable "environment" {
  type        = string
  default     = "prod"
  description = "Target deployment environment (dev, staging, prod)"
}

variable "localstack_endpoint" {
  type        = string
  default     = "http://localhost:4566"
  description = "LocalStack endpoint. Standalone learners keep 4566; override with -var if the port is taken."
}
