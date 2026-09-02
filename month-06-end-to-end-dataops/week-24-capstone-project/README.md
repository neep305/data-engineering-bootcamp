# 📂 Week 24: [최종 캡스톤 프로젝트 & 기술 인터뷰 완성] (Capstone & Career Portfolio)

> **💡 학습 가이드**  
> 지난 6개월간 학습한 **Python/SQL, Airflow, AWS S3/Cloud DW, dbt, Apache Spark, Kafka, Structured Streaming, Delta Lake/Iceberg, Terraform 및 DataOps CI/CD**의 모든 역량을 집대성하여, 실무 프로덕션 수준의 **End-to-End Enterprise Data Platform 캡스톤 프로젝트**를 완성하고 취업/이직을 위한 **기술 인터뷰 완벽 대비**를 마칩니다.  
> 본 가이드는 **데이터 계약 & 아키텍처 설계(Level 1)**부터 **Bronze-Silver-Gold 메달리온 파이프라인(Level 2)**, **E2E 통합 테스트 & SLA 벤치마크(Level 3)**, **캡스톤 포트폴리오 프로젝트 & 기술 인터뷰 10제(Level 4)**까지 단계별로 체계화되어 있습니다.  
> **모든 레벨에는 실제 동작하는 독립 실행형 파이썬 스크립트, 원클릭 시연 스크립트 및 포트폴리오 가이드가 제공됩니다.**

---

## 🗺️ 학습 로드맵 & 실습 구성

```
[Level 1: 데이터 계약 & 아키텍처 (Contract & Architecture)]
  ├─ 01_capstone_data_contract.json  👉 JSON Schema 기반 엔드투엔드 데이터 계약 정의
  ├─ 02_system_architecture_spec.md  👉 실시간/배치 하이브리드 시스템 아키텍처 다이어그램
  └─ run.py                          👉 Level 1 통합 실행 러너

[Level 2: 메달리온 레이크하우스 파이프라인 (Medallion Pipeline)]
  ├─ 01_bronze_to_silver_curation.py 👉 비구조화 Bronze 원천 로그 ➔ Silver 정제 테이블
  ├─ 02_silver_to_gold_mart.py       👉 Silver 정제 테이블 ➔ Gold Executive RFM 마트
  └─ run.py                          👉 Level 2 통합 실행 러너

[Level 3: E2E 통합 테스트 & SLA 벤치마크 (Integration & Benchmark)]
  ├─ 01_capstone_e2e_engine.py       👉 Bronze-Silver-Gold 원자적 통합 처리 엔진
  ├─ 02_sla_performance_benchmark.py 👉 10,000건 대용량 부하 처리량(Throughput) 벤치마크
  └─ run.py                          👉 Level 3 통합 실행 러너

[Level 4: 최종 캡스톤 포트폴리오 & 인터뷰 (Portfolio & Career)]
  ├─ scripts/capstone_master_pipeline.py 👉 6개월 전체 스택 집대성 마스터 파이프라인
  ├─ docker-compose.yml              👉 Kafka + Spark + Postgres E2E 전체 인프라 스택
  ├─ PORTFOLIO_GUIDE.md              👉 이력서 포트폴리오 기재 템플릿 & 실전 기술 면접 10제
  └─ run_capstone_full_demo.sh       👉 원클릭 캡스톤 프로젝트 자동화 시연 스크립트
```

---

## 🟢 Level 1: 데이터 계약 & 아키텍처
* 📄 [01_capstone_data_contract.json](./level-01-capstone-contract/01_capstone_data_contract.json)
* 📄 [02_system_architecture_spec.md](./level-01-capstone-contract/02_system_architecture_spec.md)
* 🚀 **실행 러너:** `python level-01-capstone-contract/run.py`

---

## 🟡 Level 2: 메달리온 레이크하우스 파이프라인
* 📄 [01_bronze_to_silver_curation.py](./level-02-medallion-pipeline/01_bronze_to_silver_curation.py)
* 📄 [02_silver_to_gold_mart.py](./level-02-medallion-pipeline/02_silver_to_gold_mart.py)
* 🚀 **실행 러너:** `python level-02-medallion-pipeline/run.py`

---

## 🟠 Level 3: E2E 통합 테스트 & SLA 벤치마크
* 📄 [01_capstone_e2e_engine.py](./level-03-integration-benchmark/01_capstone_e2e_engine.py)
* 📄 [02_sla_performance_benchmark.py](./level-03-integration-benchmark/02_sla_performance_benchmark.py)
* 🚀 **실행 러너:** `python level-03-integration-benchmark/run.py`

---

## 🔴 Level 4: 최종 캡스톤 포트폴리오 & 인터뷰
* 📁 [level-04-production-e2e](./level-04-production-e2e)
* 📄 [PORTFOLIO_GUIDE.md](./level-04-production-e2e/PORTFOLIO_GUIDE.md)
* 🚀 **실행 스크립트:** `bash level-04-production-e2e/run_capstone_full_demo.sh`

---

## 🛠️ 실습 과제

1. **[Level 1 과제]** [01_capstone_data_contract.json](./level-01-capstone-contract/01_capstone_data_contract.json)에 쿠폰 코드(`coupon_code`) 및 할인 금액(`discount_amount`) 필드를 추가하세요.
2. **[Level 2 과제]** [02_silver_to_gold_mart.py](./level-02-medallion-pipeline/02_silver_to_gold_mart.py)에 고객의 첫 구매일과 마지막 구매일 간의 간격을 계산하는 `lifespan_days` 지표를 추가하세요.
3. **[Level 3 과제]** [02_sla_performance_benchmark.py](./level-03-integration-benchmark/02_sla_performance_benchmark.py)에서 이벤트 수를 50,000건으로 늘려 초당 처리량을 재측정하세요.
4. **[Level 4 최종 캡스톤]** [run_capstone_full_demo.sh](./level-04-production-e2e/run_capstone_full_demo.sh)를 실행하여 6개월 전체 파이프라인의 성공을 확인하고, [PORTFOLIO_GUIDE.md](./level-04-production-e2e/PORTFOLIO_GUIDE.md)의 기술 면접 10제를 숙지하세요.

---

## 🎯 기술 면접 & 실무 Q&A

* **Q: 데이터 엔지니어로서 데이터 플랫폼을 처음부터 구축할 때 가장 우선순위로 두는 3대 설계 원칙은 무엇인가요?**
  * **A:** 
    1. **멱등성(Idempotency)과 재생 가능성(Reproducibility)**: 언제 어느 시점에 파이프라인이 재실행되더라도 중복이나 데이터 왜곡 없이 항상 동일한 최종 상태를 보장해야 합니다.
    2. **데이터 계약(Data Contract)과 품질 게이트(Quality Gate)**: 원천 데이터 변경(Schema Drift)이나 이상치가 다운스트림 마트와 BI로 전파되기 전에 인제스천 단계에서 즉시 격리(DLQ/Quarantine)해야 합니다.
    3. **관측성(Data Observability)과 운영 단순성(DataOps)**: 모니터링, 자동 알림(PagerDuty), 무중단 배포(Blue-Green) 및 코드형 인프라(Terraform)를 통해 장애 복구 시간(MTTR)을 최소화하고 확장성을 확보해야 합니다.
