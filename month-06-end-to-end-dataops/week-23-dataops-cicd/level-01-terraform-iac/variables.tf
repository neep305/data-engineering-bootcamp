variable "aws_region" {
  type        = string
  default     = "ap-northeast-2"
  description = "AWS Deployment Region"
}

variable "environment" {
  type        = string
  default     = "prod"
  description = "Target deployment environment (dev, staging, prod)"
}
