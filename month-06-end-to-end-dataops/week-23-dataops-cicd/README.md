# 📂 Week 23: DataOps, CI/CD 자동화 및 코드형 인프라 (Terraform & CI/CD)

> **💡 학습 가이드**  
> 데이터 엔지니어링의 신뢰성과 배포 속도를 엔터프라이즈 수준으로 끌어올리는 **DataOps** 방법론을 학습합니다.  
> **Terraform 코드형 인프라(IaC)**를 통한 레이크하우스 리소스 프로비저닝, **GitHub Actions CI/CD 파이프라인**, 데이터 신선도/볼륨/품질을 모니터링하는 **데이터 관측성(Data Observability)**, **블루-그린(Blue-Green) 무중단 배포 및 1초 즉시 롤백**을 마스터합니다.  
> 본 가이드는 **Terraform IaC(Level 1)**부터 **GitHub Actions CI 테스트(Level 2)**, **관측성 메트릭 & PagerDuty 알림(Level 3)**, **블루-그린 배포 & 롤백(Level 4)**까지 단계별로 체계화되어 있습니다.  
> **모든 레벨에는 실제 동작하는 독립 실행형 파이썬 스크립트 및 통합 검증 러너가 제공됩니다.**

---

## 🗺️ 학습 로드맵 & 실습 구성

```
[Level 1: 코드형 인프라 (Terraform IaC)]
  ├─ main.tf                         👉 S3 Data Lakehouse 및 Glue Catalog 선언형 인프라
  ├─ variables.tf                    👉 배포 환경(Environment) 및 리전 변수 정의
  └─ 03_terraform_plan_simulator.py  👉 Terraform plan & apply 상태 머신 시뮬레이터

[Level 2: 파이프라인 CI/CD (GitHub Actions CI)]
  ├─ .github/workflows/data_pipeline_ci.yml 👉 Lint, SQLFluff, PyTest 자동화 워크플로우
  ├─ 02_ci_test_suite.py             👉 회귀 방지 파이프라인 무결성 단위 테스트 스위트
  └─ 03_ci_runner.py                 👉 Level 2 통합 실행 러너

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

## 🟢 Level 1: 코드형 인프라 (Terraform IaC)
* 📄 [main.tf](./level-01-terraform-iac/main.tf)
* 📄 [variables.tf](./level-01-terraform-iac/variables.tf)
* 🚀 **실행 러너:** `python level-01-terraform-iac/03_terraform_plan_simulator.py`

---

## 🟡 Level 2: 파이프라인 CI/CD (GitHub Actions CI)
* 📄 [.github/workflows/data_pipeline_ci.yml](./level-02-github-actions-ci/.github/workflows/data_pipeline_ci.yml)
* 📄 [02_ci_test_suite.py](./level-02-github-actions-ci/02_ci_test_suite.py)
* 🚀 **실행 러너:** `python level-02-github-actions-ci/03_ci_runner.py`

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
