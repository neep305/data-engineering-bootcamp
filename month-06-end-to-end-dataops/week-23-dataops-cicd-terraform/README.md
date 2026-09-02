# 📂 Week 23: DataOps, CI/CD & IaC (Terraform & GitHub Actions)

---

## 1. 🎯 학습 목표
* Terraform(IaC)을 사용하여 클라우드 스토리지(S3), IAM Role 등 데이터 인프라를 코드로 프로비저닝하고 관리합니다.
* GitHub Actions를 활용해 Airflow DAG 문법 검증(Pytest) 및 dbt 모델 컴파일/테스트를 자동화하는 CI/CD 파이프라인을 구축합니다.
* Grafana / Metabase / Apache Superset을 연동하여 데이터 파이프라인 지표 및 비즈니스 마트를 시각화합니다.

---

## 2. 📖 핵심 개념 요약

### 1) IaC (Infrastructure as Code)
* 클라우드 리소스를 웹 콘솔에서 수동 클릭으로 생성하지 않고 코드로 정의하여 개발(Dev), 스테이징(Stage), 운영(Prod) 환경의 인프라 일관성을 보장하고 변경 이력을 추적합니다.

### 2) Continuous Integration for Data
* PR(Pull Request)이 생성될 때마다 자동으로 SQL 문법 체크(SQLFluff), Airflow DAG 순환 참조 및 로드 에러(Pytest), dbt 유효성 검사를 수행하여 운영 배포 전 결함을 차단합니다.

---

## 3. 💻 실전 예시 코드

### [Terraform S3 Data Lake 프로비저닝] `main.tf`
```hcl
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
  region = "ap-northeast-2"
}

resource "aws_s3_bucket" "datalake_raw" {
  bucket = "company-analytics-datalake-prod"

  tags = {
    Environment = "Production"
    ManagedBy   = "Terraform"
  }
}

resource "aws_s3_bucket_lifecycle_configuration" "datalake_lifecycle" {
  bucket = aws_s3_bucket.datalake_raw.id

  rule {
    id     = "archive-old-raw-data"
    status = "Enabled"

    transition {
      days          = 30
      storage_class = "STANDARD_IA"
    }

    transition {
      days          = 90
      storage_class = "GLACIER"
    }
  }
}
```

### [GitHub Actions CI/CD 워크플로우] `.github/workflows/data_ci.yml`
```yaml
name: Data Platform CI/CD

on:
  pull_request:
    branches: [ main ]

jobs:
  validate-dags-and-dbt:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout Code
        uses: actions/checkout@v3

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'

      - name: Install Lint & Test Tools
        run: |
          pip install flake8 pytest apache-airflow dbt-core

      - name: Lint DAGs & Scripts
        run: |
          flake8 src/ dags/ --max-line-length=120

      - name: Test Airflow DAG Integrity (Pytest)
        run: |
          pytest tests/test_dag_integrity.py
```

---

## 4. 🛠️ 실습 과제
1. GitHub Actions 워크플로우를 생성하고, Airflow DAG 파일에 의도적으로 순환 참조 오류(`cycle`)를 넣었을 때 PR 빌드가 실패하는지 테스트하세요.
2. Terraform 코드를 작성하여 로컬에서 `terraform plan` 및 `terraform apply`를 실행해 인프라 생명주기를 경험하세요.

---

## 5. 🎯 기술 면접 & 실무 Q&A
* **Q: 데이터 파이프라인에서 CI/CD(DataOps)를 적용할 때 반드시 포함해야 하는 테스트 유형들은?**
  * **A:** 1) **DAG 무결성 테스트(Pytest):** DAG 파싱 에러, 순환 참조(Cycle), Top-level 성능 병목 여부 검증. 2) **SQL 린팅(SQLFluff):** 쿼리 스타일 가이드 및 문법 검증. 3) **dbt Data Tests:** 모델의 고유성(`unique`), 결측값(`not_null`), 외래키 정합성 검증. 4) **Dry-run/Sandbox 테스트:** 실제 DW에 소량의 샘플 데이터를 흘려 변환 로직의 정합성을 사전 검증합니다.
