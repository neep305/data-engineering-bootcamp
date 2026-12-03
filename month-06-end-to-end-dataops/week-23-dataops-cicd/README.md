# 📂 Week 23: DataOps, CI/CD 자동화 및 코드형 인프라 (Terraform & CI/CD)

> **💡 학습 가이드**  
> 데이터 엔지니어링의 신뢰성과 배포 속도를 엔터프라이즈 수준으로 끌어올리는 **DataOps** 방법론을 학습합니다.  
> **Terraform 코드형 인프라(IaC)**를 통한 레이크하우스 리소스 프로비저닝, **GitHub Actions CI/CD 파이프라인**, 데이터 신선도/볼륨/품질을 모니터링하는 **데이터 관측성(Data Observability)**, **블루-그린(Blue-Green) 무중단 배포 및 1초 즉시 롤백**을 마스터합니다.  
> 본 가이드는 **Terraform IaC(Level 1)**부터 **GitHub Actions CI 테스트(Level 2)**, **관측성 메트릭 & PagerDuty 알림(Level 3)**, **블루-그린 배포 & 롤백(Level 4)**까지 단계별로 체계화되어 있습니다.  
> **모든 레벨에는 실제 동작하는 독립 실행형 파이썬 스크립트 및 통합 검증 러너가 제공됩니다.**

---

## 🗺️ 학습 로드맵 & 실습 구성

```
[Level 1: 코드형 인프라 (Terraform IaC) — LocalStack 대상 실제 배포]
  ├─ main.tf                         👉 S3 Data Lakehouse + 버전 관리 + DynamoDB 카탈로그 선언형 인프라
  ├─ variables.tf                    👉 배포 환경(Environment)/리전/LocalStack 엔드포인트 변수
  └─ 03_terraform_runner.py          👉 실제 terraform init/plan/apply 실행 + boto3 로 생성 검증

[Level 2: 파이프라인 CI/CD (GitHub Actions CI) — 실제 도구 실행]
  ├─ .github/workflows/data_pipeline_ci.yml 👉 flake8, SQLFluff, PyTest 자동화 워크플로우
  ├─ models/staging_sales.sql        👉 sqlfluff lint 이 실제로 검사하는 SQL 모델
  ├─ 02_ci_test_suite.py             👉 pytest 로 수집·실행되는 실제 단위 테스트 스위트
  └─ 03_ci_runner.py                 👉 flake8/sqlfluff/pytest 를 subprocess 로 실제 호출하는 러너

[Level 3: 데이터 관측성 & 알림 (Observability & Alerts)]
  ├─ 01_observability_metrics_collector.py 👉 Freshness, Volume, Schema, Quality 4대 지표 수집
  ├─ 02_alert_router_pagerduty.py    👉 심각도 기반 PagerDuty 긴급 호출 & Slack 알림 라우터
  └─ 03_observability_runner.py      👉 Level 3 통합 실행 러너

[Level 4: DataOps 무중단 배포 & 롤백 (Blue-Green Deployment)]
  ├─ 01_blue_green_deployment_manager.py 👉 다운타임 0초 뷰 스왑(View Swap) 블루-그린 배포
  ├─ 02_rollback_engine.py           👉 이상 감지 시 1초 즉시 이전 버전(Blue) 복원
  └─ 03_dataops_master_runner.py     👉 Week 23 전체 실습 마스터 검증 러너
```

---

## ⚙️ 사전 준비 (Prerequisites)

이 주차의 Level 1/2 는 **가짜 print 가 아니라 실제 도구를 실행**합니다. 아래를 먼저 준비하세요.

```bash
# 1) 파이썬 의존성 (boto3, pytest, sqlfluff, flake8)
pip install -r requirements.txt

# 2) Terraform CLI (Level 1)  —  macOS 예시
brew install terraform            # 또는 https://developer.hashicorp.com/terraform/install

# 3) LocalStack 컨테이너 (Level 1) — 실제 AWS 비용 0원, 로컬 에뮬레이터
#    community 에디션(3.8.1)은 토큰 없이 S3/DynamoDB 를 지원합니다.
docker run -d --name week23_localstack -p 4566:4566 localstack/localstack:3.8.1
curl -s http://localhost:4566/_localstack/health   # s3 "available" 확인
```

> 4566 포트가 이미 사용 중이면 `-p 4567:4566` 으로 띄운 뒤,
> Level 1 러너 실행 시 `LOCALSTACK_ENDPOINT=http://localhost:4567` 환경변수를 주면 됩니다.

---

## 🟢 Level 1: 코드형 인프라 (Terraform IaC, LocalStack 실제 배포)
* 📄 [main.tf](./level-01-terraform-iac/main.tf) — S3 raw/curated 버킷 + 버전 관리 + DynamoDB 카탈로그
* 📄 [variables.tf](./level-01-terraform-iac/variables.tf)
* 🚀 **배포 실행:** `python level-01-terraform-iac/03_terraform_runner.py`
  * 실제 `terraform init/plan/apply` 를 호출하고 **boto3 로 LocalStack 에 질의**하여 리소스 생성 검증
* 🗑️ **teardown:** `python level-01-terraform-iac/03_terraform_runner.py --destroy`
  * 또는 `cd level-01-terraform-iac && terraform destroy -auto-approve`

검증 예시(생성 후 직접 확인):
```bash
aws --endpoint-url=http://localhost:4566 s3 ls
aws --endpoint-url=http://localhost:4566 s3api get-bucket-versioning --bucket prod-lakehouse-raw-zone
aws --endpoint-url=http://localhost:4566 dynamodb list-tables
```

> 💡 **왜 Glue 가 아니라 DynamoDB?** 실무 프로덕션 AWS 라면 `aws_glue_catalog_database` 를 씁니다.
> 다만 LocalStack **Community** 는 Glue 를 지원하지 않으므로(Pro 전용), Apache Iceberg 의
> **DynamoDB Catalog** 와 동일한 실무 패턴으로 카탈로그를 구현했습니다. main.tf 에 프로덕션용
> Glue 리소스 형태를 주석으로 함께 남겨두었습니다.

---

## 🟡 Level 2: 파이프라인 CI/CD (GitHub Actions CI, 실제 도구 실행)
* 📄 [.github/workflows/data_pipeline_ci.yml](./level-02-github-actions-ci/.github/workflows/data_pipeline_ci.yml) — CI 워크플로우 (로컬 러너와 동일한 3단계)
* 📄 [models/staging_sales.sql](./level-02-github-actions-ci/models/staging_sales.sql) — sqlfluff 가 실제 검사하는 SQL 모델
* 📄 [02_ci_test_suite.py](./level-02-github-actions-ci/02_ci_test_suite.py) — pytest 로 실행되는 실제 단위 테스트
* 🚀 **실행 러너:** `python level-02-github-actions-ci/03_ci_runner.py`
  * `flake8` → `sqlfluff lint models/` → `pytest` 를 subprocess 로 **실제 호출**하고 실제 exit code 로 성공/실패 판정
  * 워크플로우 YAML 의 `run:` 단계가 이 러너와 동일하므로 **"로컬에서 통과하면 CI 에서도 통과"**

---

## 🟠 Level 3: 데이터 관측성 & 알림 (Observability & Alerts)
* 📄 [01_observability_metrics_collector.py](./level-03-observability-alerts/01_observability_metrics_collector.py)
* 📄 [02_alert_router_pagerduty.py](./level-03-observability-alerts/02_alert_router_pagerduty.py)
* 🚀 **실행 러너:** `python level-03-observability-alerts/03_observability_runner.py`

---

## 🔴 Level 4: DataOps 무중단 배포 & 롤백 (Blue-Green Deployment)
* 📄 [01_blue_green_deployment_manager.py](./level-04-blue-green-deployment/01_blue_green_deployment_manager.py)
* 📄 [02_rollback_engine.py](./level-04-blue-green-deployment/02_rollback_engine.py)
* 📄 [03_dataops_master_runner.py](./level-04-blue-green-deployment/03_dataops_master_runner.py)
* 🚀 **통합 실행:** `python level-04-blue-green-deployment/03_dataops_master_runner.py`

---

## 🛠️ 실습 과제

1. **[Level 1 과제]** [main.tf](./level-01-terraform-iac/main.tf)에 S3 버킷 버전 관리(`aws_s3_bucket_versioning`) 리소스를 추가하세요.
2. **[Level 2 과제]** [02_ci_test_suite.py](./level-02-github-actions-ci/02_ci_test_suite.py)에 날짜 포맷(`YYYY-MM-DD`) 검증 assertion 함수를 추가하세요.
3. **[Level 3 과제]** [01_observability_metrics_collector.py](./level-03-observability-alerts/01_observability_metrics_collector.py)에서 데이터 유입 지연이 60분을 초과할 때 CRITICAL 경보를 발생시키도록 수정하세요.
4. **[Level 4 과제]** [01_blue_green_deployment_manager.py](./level-04-blue-green-deployment/01_blue_green_deployment_manager.py)를 실행하여 뷰 교체 중 기존 연결된 세션의 쿼리가 끊기지 않는 이유를 설명하세요.

---

## 🎯 기술 면접 & 실무 Q&A

* **Q: 데이터 파이프라인에서 소프트웨어 엔지니어링의 CI/CD와 다른 DataOps만의 고유한 챌린지는 무엇인가요?**
  * **A:** 일반 소프트웨어 CI/CD는 코드 바이너리의 컴파일 및 단위 테스트만 통과하면 배포가 가능하지만, **DataOps는 '코드(Code)'뿐만 아니라 끊임없이 변화하는 '데이터(Data State)' 자체의 신뢰성**을 검증해야 합니다. 코드는 정상이어도 원천 데이터의 포맷 변경(Schema Drift), 이상치 유입(Volume Anomaly), 데이터 누락 등이 발생할 수 있으므로, **1) 테스트 환경에서의 실데이터 샘플 기반 데이터 계약(Contract) 검증**, **2) 블루-그린 뷰 스왑을 통한 무중단 배포**, **3) 배포 후 데이터 관측성(Data Observability)을 통한 이상치 실시간 감지 및 자동 롤백 체계**가 필수적으로 결합되어야 합니다.
