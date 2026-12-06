# 📂 Week 08: [Month 2 종합 미션] 프로덕션 배치 파이프라인 구축 (Production Batch Pipeline)

> **💡 학습 가이드**  
> 2개월 차(차원 모델링, SCD Type 2, Airflow DAG, 스케줄링, 장애 방어)에서 학습한 모든 지식을 집대성하여, **실제 프로덕션 수준의 엔터프라이즈 배치 파이프라인**을 완성합니다.  
> 본 가이드는 **원천 데이터 수집 & 스키마 검증(Level 1)**부터 **차원(SCD2) & 팩트 증분 멱등 적재(Level 2)**, **데이터 품질 검증 & 이상치 모니터링(Level 3)**, **Airflow DAG + DW E2E 통합 프로젝트(Level 4)**까지 난이도별 4단계로 구성되어 있습니다.  
> **모든 레벨에는 각각 3개씩, 총 12개의 실제 독립 실행 가능한 모듈 및 원클릭 검증 스크립트가 제공됩니다.**
> **✅ Level 1~3 은 재사용 가능한 파이프라인 로직 모듈이며, Level 4 는 이 로직을 오케스트레이션하는 진짜 Apache Airflow 2.9.3 DAG 입니다. 실제 PostgreSQL DW(Docker) 를 대상으로 end-to-end 실행되어 모든 태스크가 SUCCESS 로 검증되었습니다.**

---

## ⚙️ 실습 환경 설정 (Setup)

Level 4 종합 미션은 실제 Airflow DAG(`month2_enterprise_batch_pipeline`)가 각 단계를 개별 태스크로
오케스트레이션합니다: `stage_and_validate → load_dim_scd2 → load_fact_incremental → quality_gate
→ volume_anomaly → audit_log`. 데이터 품질 게이트는 실패 시 실제 `AirflowException` 을 던져 태스크를
FAILED 로 만듭니다. DW 백엔드는 `MONTH2_PG_DSN` 지정 시 실제 PostgreSQL, 미지정 시 sqlite 로 동작합니다.

```bash
# 1) 가상환경 + Airflow 설치 (공식 constraints 필수)
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt \
  --constraint "https://raw.githubusercontent.com/apache/airflow/constraints-2.9.3/constraints-3.12.txt"

# 2) 원클릭 E2E: PostgreSQL DW 기동 → Airflow DAG end-to-end 실행 → 결과/감사로그 조회
bash level-04-production-e2e/run_e2e_mission.sh 2026-08-30

# --- 또는 수동 검증 ---
export MONTH2_PG_DSN="host=localhost port=5435 dbname=analytics_dw user=de_user password=de_password123"
export AIRFLOW_HOME="$(pwd)/.airflow_home" AIRFLOW__CORE__LOAD_EXAMPLES=False
export AIRFLOW__CORE__DAGS_FOLDER="$(pwd)/level-04-production-e2e/dags"
airflow db migrate
airflow dags list-import-errors                                   # 파싱 오류 0건
airflow dags test month2_enterprise_batch_pipeline 2026-08-30     # 전 태스크 SUCCESS
```

> 💡 품질 게이트를 실제로 실패시키려면 fact 테이블에 음수 금액 행을 넣고
> `airflow tasks test month2_enterprise_batch_pipeline quality_gate 2026-08-30` 를 실행하면
> `AirflowException: 품질 실패...` 로 태스크가 FAILED(exit 1) 됩니다.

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

> ✅ **자동 채점 & 정답:** 과제를 풀고 [`exercises/check.py`](./exercises/README.md)로 채점하세요. 정답과 해설은 [`exercises/solutions/`](./exercises/solutions/ANSWERS.md)에 있습니다.

1. **[Level 1 과제]** [02_schema_validator.py](./level-01-staging-validation/02_schema_validator.py)에 날짜 포맷(`YYYY-MM-DDTHH:MM:SS`) 검증 정규식을 추가하세요.
2. **[Level 2 과제]** [01_dim_customer_scd2_loader.py](./level-02-incremental-mart/01_dim_customer_scd2_loader.py)를 수정하여 전화번호(`phone_number`) 변경 시에도 새로운 버전 행이 발급되도록 기능을 확장하세요.
3. **[Level 3 과제]** [01_null_and_range_checker.py](./level-03-quality-monitoring/01_null_and_range_checker.py)에 참조 무결성 검증(`fact_daily_sales.user_sk`가 `dim_user_scd2.user_sk`에 존재하는지) 룰을 추가하세요.
4. **[Level 4 종합 미션]** [run_e2e_mission.sh](./level-04-production-e2e/run_e2e_mission.sh)를 실행하여 전체 파이프라인의 성공 로그를 확인하고 산출된 감사 로그(`pipeline_audit_log`) 화면을 제출하세요.

---

## 🎯 기술 면접 & 실무 Q&A

* **Q: 데이터 파이프라인에서 데이터 품질 검증(Data Quality Gate)을 어느 단계에 배치해야 하나요?**
  * **A:** 품질 검증은 **1) 원천 추출 직후(Staging Validation):** 스키마 일치 및 필수 필드 결측 검사, **2) 비즈니스 가공 후 DW 적재 전(Pre-load Assertion):** 값의 허용 범위 및 유일성 검사, **3) DW 적재 직후(Post-load Audit):** 일별 건수 급감/급증 이상치 탐지 및 부모-자식 참조 무결성 검사의 **3단계 다층 방어 구조**로 배치하는 것이 엔터프라이즈 모범 사례입니다.
