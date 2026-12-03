# Terraform Data Lakehouse Infrastructure Specification
#
# 이 코드는 실제 클라우드 비용 없이 LocalStack(로컬 AWS 에뮬레이터)에 대해
# `terraform init/plan/apply` 를 진짜로 실행하도록 구성되어 있습니다.
# LocalStack 컨테이너를 먼저 띄운 뒤(README 참고) 03_terraform_runner.py 를 실행하세요.
terraform {
  required_version = ">= 1.5.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

# LocalStack 연동용 AWS Provider 설정 (표준 패턴)
# - access_key/secret_key 는 더미값("test") 이면 충분합니다.
# - endpoints 블록으로 모든 API 호출을 LocalStack 으로 우회시킵니다.
# - skip_* 플래그로 실제 AWS 자격증명/메타데이터 검증을 건너뜁니다.
provider "aws" {
  region                      = var.aws_region
  access_key                  = "test"
  secret_key                  = "test"
  skip_credentials_validation = true
  skip_metadata_api_check     = true
  skip_requesting_account_id  = true
  s3_use_path_style           = true

  endpoints {
    s3       = var.localstack_endpoint
    dynamodb = var.localstack_endpoint
    sts      = var.localstack_endpoint
    iam      = var.localstack_endpoint
  }
}

# 1. Lakehouse S3 Storage
resource "aws_s3_bucket" "lakehouse_raw" {
  bucket = "${var.environment}-lakehouse-raw-zone"
}

resource "aws_s3_bucket" "lakehouse_curated" {
  bucket = "${var.environment}-lakehouse-curated-zone"
}

# 2. Lakehouse 메타데이터 카탈로그 (DynamoDB Catalog 패턴)
#
#    실무 프로덕션 AWS 에서는 아래처럼 Glue Data Catalog 를 씁니다:
#
#      resource "aws_glue_catalog_database" "lakehouse_catalog" {
#        name = "${var.environment}_analytics_catalog"
#      }
#
#    다만 LocalStack Community 에디션은 Glue 를 지원하지 않으므로(Pro 전용),
#    Apache Iceberg 의 DynamoDB Catalog 와 동일한 실무 패턴으로 카탈로그
#    메타데이터를 DynamoDB 테이블에 저장합니다. 개념(선언형 카탈로그 프로비저닝)은
#    동일하며, 무료/로컬 환경에서 실제로 apply 가 됩니다.
resource "aws_dynamodb_table" "lakehouse_catalog" {
  name         = "${var.environment}_analytics_catalog"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "namespace"
  range_key    = "table_name"

  attribute {
    name = "namespace"
    type = "S"
  }

  attribute {
    name = "table_name"
    type = "S"
  }

  tags = {
    Environment = var.environment
    Purpose     = "lakehouse-metadata-catalog"
  }
}

# 3. [실습 과제 해답] Raw 존 버킷에 버전 관리(Versioning) 활성화
#    - 객체를 덮어써도 이전 버전이 보존되어 실수로 인한 데이터 유실을 방지합니다.
#    - `terraform apply` 후 03_terraform_runner.py 가 LocalStack 에 실제로
#      Versioning=Enabled 상태가 반영됐는지 boto3 로 검증합니다.
resource "aws_s3_bucket_versioning" "lakehouse_raw_versioning" {
  bucket = aws_s3_bucket.lakehouse_raw.id

  versioning_configuration {
    status = "Enabled"
  }
}

# 출력값: 러너 스크립트가 검증에 참고할 수 있도록 리소스 식별자 노출
output "raw_bucket_name" {
  value = aws_s3_bucket.lakehouse_raw.bucket
}

output "curated_bucket_name" {
  value = aws_s3_bucket.lakehouse_curated.bucket
}

output "catalog_table_name" {
  value = aws_dynamodb_table.lakehouse_catalog.name
}
