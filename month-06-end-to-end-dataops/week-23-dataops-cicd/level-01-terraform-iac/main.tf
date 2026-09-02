# Terraform Data Lakehouse Infrastructure Specification
terraform {
  required_version = ">= 1.5.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

# 1. Lakehouse S3 Storage
resource "aws_s3_bucket" "lakehouse_raw" {
  bucket = "${var.environment}-lakehouse-raw-zone"
}

resource "aws_s3_bucket" "lakehouse_curated" {
  bucket = "${var.environment}-lakehouse-curated-zone"
}

# 2. Glue Data Catalog
resource "aws_glue_catalog_database" "lakehouse_catalog" {
  name = "${var.environment}_analytics_catalog"
}
