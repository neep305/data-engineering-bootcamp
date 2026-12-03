# 📂 Week 12: [Month 3 종합 미션] 클라우드 ELT 데이터 파이프라인 (Cloud ELT Pipeline)

> **💡 학습 가이드**  
> 3개월 차(AWS S3/IAM 보안, Cloud DW 파티셔닝/비용 최적화, dbt 변환 및 테스트)에서 학습한 모든 기술을 결합하여, **엔터프라이즈급 Cloud ELT 파이프라인**을 완성합니다.  
> 본 가이드는 **Cloud Storage ➔ Staging Ingestion(Level 1)**부터 **dbt Core Marts Transform(Level 2)**, **Source Freshness & Data Observability(Level 3)**, **Cloud ELT E2E 프로젝트(Level 4)**까지 단계별로 체계화되어 있습니다.  
> **모든 레벨에는 실제 코드, DDL, 모델 SQL 및 원클릭 검증 스크립트가 제공됩니다.** 특히 Level 2(dbt Transform)는 실제 `dbt` CLI + DuckDB로 동작하므로, `models/` SQL을 수정하면 러너 출력이 실제로 바뀝니다.

---

## ⚙️ 환경 설정 (Level 2 dbt + DuckDB)

Level 2 dbt 변환은 로컬 파일 기반 **DuckDB** 어댑터를 사용하며 **Docker나 클라우드 계정이 필요 없습니다.** (`week12.duckdb` 파일 1개로 동작)

```bash
cd level-02-dbt-transform

# 1. dbt-core + dbt-duckdb 설치
pip install -r requirements.txt

# 2. 시드 데이터 로드 → dbt 변환 → 마트 확인 (러너가 dbt seed/run을 실제 호출)
python run.py

# 또는 dbt CLI를 직접 실행
dbt seed --profiles-dir .
dbt run  --profiles-dir .
```

> `models/staging/stg_cloud_sales.sql`(환율 환산 로직)을 편집한 뒤 `python run.py`를 다시 실행하면 `fct_cloud_revenue_daily` 마트 결과가 그대로 바뀝니다.

---

## 🗺️ 학습 로드맵 & 실습 구성

```
[Level 1: Storage 수집 & Staging (Storage Ingestion)]
  ├─ 01_s3_to_staging_loader.py      👉 S3 파케이 파일 다운로드 및 Staging 벌크 로더
  ├─ 02_staging_schema.sql           👉 Staging DDL 스키마
  └─ run.py                          👉 Level 1 통합 실행 러너

[Level 2: dbt Core 마트 변환 (dbt Transform)]
  ├─ 01_dbt_core_mart_transform.py   👉 dbt Staging ➔ fct_cloud_revenue_daily 빌드
  ├─ models/staging/stg_cloud_sales.sql 👉 통화 환율 환산 Staging SQL
  ├─ models/marts/fct_cloud_revenue_daily.sql 👉 국가별 일일 매출 집계 마트 SQL
  └─ run.py                          👉 Level 2 통합 실행 러너

[Level 3: 데이터 신선도 & 관측성 (Freshness & Observability)]
  ├─ 01_freshness_checker.py         👉 SLA 12h/24h 기준 Source Freshness 감시 엔진
  ├─ 02_elementary_observability.py  👉 스키마 드리프트 및 불일치 감지 관측성 도구
  └─ run.py                          👉 Level 3 통합 실행 러너

[Level 4: Month 3 종합 Cloud ELT 프로젝트 (Production E2E)]
  ├─ scripts/cloud_elt_pipeline.py   👉 Ingestion + dbt + Observability 통합 파이프라인
  ├─ docker-compose.yml              👉 Cloud DW PostgreSQL 서비스 스택
  └─ run_e2e_cloud_elt.sh            👉 원클릭 종합 미션 검증 스크립트
```

---

## 🟢 Level 1: Storage 수집 & Staging
* 📄 [01_s3_to_staging_loader.py](./level-01-storage-ingest/01_s3_to_staging_loader.py)
* 📄 [02_staging_schema.sql](./level-01-storage-ingest/02_staging_schema.sql)
* 🚀 **실행 러너:** `python level-01-storage-ingest/run.py`

---

## 🟡 Level 2: dbt Core 마트 변환
* 📄 [01_dbt_core_mart_transform.py](./level-02-dbt-transform/01_dbt_core_mart_transform.py)
* 📄 [stg_cloud_sales.sql](./level-02-dbt-transform/models/staging/stg_cloud_sales.sql)
* 📄 [fct_cloud_revenue_daily.sql](./level-02-dbt-transform/models/marts/fct_cloud_revenue_daily.sql)
* 🚀 **실행 러너:** `python level-02-dbt-transform/run.py`

---

## 🟠 Level 3: 데이터 신선도 & 관측성
* 📄 [01_freshness_checker.py](./level-03-observability-freshness/01_freshness_checker.py)
* 📄 [02_elementary_observability.py](./level-03-observability-freshness/02_elementary_observability.py)
* 🚀 **실행 러너:** `python level-03-observability-freshness/run.py`

---

## 🔴 Level 4: Month 3 종합 Cloud ELT 프로젝트
* 📁 [level-04-production-e2e](./level-04-production-e2e)
* 🚀 **실행 스크립트:** `bash level-04-production-e2e/run_e2e_cloud_elt.sh`

---

## 🛠️ 실습 과제

1. **[Level 1 과제]** [01_s3_to_staging_loader.py](./level-01-storage-ingest/01_s3_to_staging_loader.py)에 지수 백오프(Exponential Backoff) 재시도 로직을 결합하세요.
2. **[Level 2 과제]** [stg_cloud_sales.sql](./level-02-dbt-transform/models/staging/stg_cloud_sales.sql)에 엔화(`JPY`, 환율 100엔=900원 기준 USD 변환) 지원 케이스를 추가하세요.
3. **[Level 3 과제]** [01_freshness_checker.py](./level-03-observability-freshness/01_freshness_checker.py)를 실행하여 지연 도착 데이터 감지 시 슬랙 알림 웹훅을 발송하도록 확장하세요.
4. **[Level 4 종합 미션]** [run_e2e_cloud_elt.sh](./level-04-production-e2e/run_e2e_cloud_elt.sh)를 실행하여 E2E 테스트 통과 로그를 확인하세요.

---

## 🎯 기술 면접 & 실무 Q&A

* **Q: 전통적인 ETL과 모던 데이터 스택의 ELT 방식의 근본적인 차이는 무엇인가요?**
  * **A:** 전통적인 **ETL(Extract-Transform-Load)**은 원천 데이터를 추출한 후 Airflow나 전용 ETL 서버의 메모리/디스크에서 변환(T)을 거쳐 DW에 최종 적재(L)하므로 대용량 처리 시 ETL 서버의 컴퓨팅 병목이 발생합니다. 반면 **ELT(Extract-Load-Transform)**는 원천 데이터를 가공 없이 그대로 클라우드 DW의 Staging 테이블로 고속 적재(EL)한 뒤, **클라우드 DW(BigQuery/Snowflake)의 분산 MPP 쿼리 엔진과 dbt를 활용하여 내부에서 초고속으로 변환(T)**하므로 데이터 파이프라인의 처리 속도와 유연성이 수십 배 향상됩니다.
