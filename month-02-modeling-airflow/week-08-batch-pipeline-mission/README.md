# 📂 Week 08: [Month 2 종합 미션] 프로덕션 배치 파이프라인 구축 (Production Batch Pipeline)

> **💡 학습 가이드**  
> 2개월 차(차원 모델링, SCD Type 2, Airflow DAG, 스케줄링, 장애 방어)에서 학습한 모든 지식을 집대성하여, **실제 프로덕션 수준의 엔터프라이즈 배치 파이프라인**을 완성합니다.  
> 본 가이드는 **원천 데이터 수집 & 스키마 검증(Level 1)**부터 **차원(SCD2) & 팩트 증분 멱등 적재(Level 2)**, **데이터 품질 검증 & 이상치 모니터링(Level 3)**, **Airflow DAG + DW E2E 통합 프로젝트(Level 4)**까지 난이도별 4단계로 구성되어 있습니다.  
> **모든 레벨에는 각각 3개씩, 총 12개의 실제 독립 실행 가능한 모듈 및 원클릭 검증 스크립트가 제공됩니다.**

---

## 🗺️ 학습 로드맵 & 실습 구성

```
[Level 1: 원천 수집 & 스테이징 검증 (Staging & Validation)]
  ├─ 01_raw_data_ingest.py           👉 원천 JSONL 로그 추출 및 스테이징 파일 저장
  ├─ 02_schema_validator.py          👉 필수 필드 및 음수 금액 필터링 스키마 검증기
  └─ run.py                          👉 Level 1 통합 실행 러너

[Level 2: 차원 & 팩트 증분 적재 (Incremental Mart)]
  ├─ 01_dim_customer_scd2_loader.py  👉 고객 등급/거주지 변경 이력 보존 SCD Type 2 적재
  ├─ 02_fact_sales_incremental_loader.py 👉 주문 팩트 테이블 멱등적 증분 UPSERT 적재
  └─ run.py                          👉 Level 2 통합 실행 러너

[Level 3: 데이터 품질 & 모니터링 (Quality & Observability)]
  ├─ 01_null_and_range_checker.py    👉 Null, 음수, PK 유일성 자동 Assertion 게이트웨이
  ├─ 02_anomaly_volume_detector.py   👉 7일 평균 대비 수집 데이터 볼륨 급감/급증 이상치 탐지
  └─ run.py                          👉 Level 3 통합 실행 러너

[Level 4: Month 2 종합 프로덕션 파이프라인 (Production E2E)]
  ├─ dags/month2_production_batch_dag.py 👉 Airflow 오케스트레이션 DAG
  ├─ scripts/pipeline_engine.py      👉 모듈화된 SCD2 + Fact + Data Quality 엔진
  ├─ docker-compose.yml              👉 DW PostgreSQL 서비스 스택
  └─ run_e2e_mission.sh              👉 원클릭 종합 미션 자동화 검증 스크립트
```

---

## 🟢 Level 1: 원천 수집 & 스테이징 검증

* 📄 [01_raw_data_ingest.py](./level-01-staging-validation/01_raw_data_ingest.py)
* 📄 [02_schema_validator.py](./level-01-staging-validation/02_schema_validator.py)
* 🚀 **실행 러너:** `python level-01-staging-validation/run.py`

---

## 🟡 Level 2: 차원 & 팩트 증분 적재

* 📄 [01_dim_customer_scd2_loader.py](./level-02-incremental-mart/01_dim_customer_scd2_loader.py)
* 📄 [02_fact_sales_incremental_loader.py](./level-02-incremental-mart/02_fact_sales_incremental_loader.py)
* 🚀 **실행 러너:** `python level-02-incremental-mart/run.py`

---

## 🟠 Level 3: 데이터 품질 & 모니터링

* 📄 [01_null_and_range_checker.py](./level-03-quality-monitoring/01_null_and_range_checker.py)
* 📄 [02_anomaly_volume_detector.py](./level-03-quality-monitoring/02_anomaly_volume_detector.py)
* 🚀 **실행 러너:** `python level-03-quality-monitoring/run.py`

---

## 🔴 Level 4: Month 2 종합 프로덕션 파이프라인

* 📁 [level-04-production-e2e](./level-04-production-e2e)
* 🚀 **실행 스크립트:** `bash level-04-production-e2e/run_e2e_mission.sh`

---

## 🛠️ 실습 과제

1. **[Level 1 과제]** [02_schema_validator.py](./level-01-staging-validation/02_schema_validator.py)에 날짜 포맷(`YYYY-MM-DDTHH:MM:SS`) 검증 정규식을 추가하세요.
2. **[Level 2 과제]** [01_dim_customer_scd2_loader.py](./level-02-incremental-mart/01_dim_customer_scd2_loader.py)를 수정하여 전화번호(`phone_number`) 변경 시에도 새로운 버전 행이 발급되도록 기능을 확장하세요.
3. **[Level 3 과제]** [01_null_and_range_checker.py](./level-03-quality-monitoring/01_null_and_range_checker.py)에 참조 무결성 검증(`fact_daily_sales.user_sk`가 `dim_user_scd2.user_sk`에 존재하는지) 룰을 추가하세요.
4. **[Level 4 종합 미션]** [run_e2e_mission.sh](./level-04-production-e2e/run_e2e_mission.sh)를 실행하여 전체 파이프라인의 성공 로그를 확인하고 산출된 감사 로그(`pipeline_audit_log`) 화면을 제출하세요.

---

## 🎯 기술 면접 & 실무 Q&A

* **Q: 데이터 파이프라인에서 데이터 품질 검증(Data Quality Gate)을 어느 단계에 배치해야 하나요?**
  * **A:** 품질 검증은 **1) 원천 추출 직후(Staging Validation):** 스키마 일치 및 필수 필드 결측 검사, **2) 비즈니스 가공 후 DW 적재 전(Pre-load Assertion):** 값의 허용 범위 및 유일성 검사, **3) DW 적재 직후(Post-load Audit):** 일별 건수 급감/급증 이상치 탐지 및 부모-자식 참조 무결성 검사의 **3단계 다층 방어 구조**로 배치하는 것이 엔터프라이즈 모범 사례입니다.
