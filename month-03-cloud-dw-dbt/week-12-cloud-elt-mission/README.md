# 📂 Week 12: [Month 3 종합 미션] 클라우드 ELT 데이터 파이프라인 (Cloud ELT Pipeline)

> **💡 학습 가이드**  
> 3개월 차(AWS S3/IAM 보안, Cloud DW 파티셔닝/비용 최적화, dbt 변환 및 테스트)에서 학습한 모든 기술을 결합하여, **엔터프라이즈급 Cloud ELT 파이프라인**을 완성합니다.  
> 본 가이드는 **Cloud Storage ➔ Staging Ingestion(Level 1)**부터 **dbt Core Marts Transform(Level 2)**, **Source Freshness & Data Observability(Level 3)**, **Cloud ELT E2E 프로젝트(Level 4)**까지 단계별로 체계화되어 있습니다.  
> **모든 레벨에는 실제 코드, DDL, 모델 SQL 및 원클릭 검증 스크립트가 제공됩니다.** 특히 Level 2(dbt Transform)는 실제 `dbt` CLI + DuckDB로 동작하므로, `models/` SQL을 수정하면 러너 출력이 실제로 바뀝니다. Level 3(관측성)도 실제 `dbt source freshness`·모델 계약과 Prometheus 지표로 동작합니다.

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

## ⚙️ 환경 설정 (Level 3 Freshness & Observability: dbt + Prometheus)

Level 3도 **Docker나 클라우드 계정 없이** 로컬 DuckDB(`week12_observability.duckdb`)에서 실제 도구로 동작합니다.

| 무엇을 | 실제 도구 |
| --- | --- |
| 원천 신선도 SLA 감시 | `dbt source freshness` (`models/sources.yml`의 `warn_after 12h` / `error_after 24h`) |
| 스키마 드리프트 감지 | dbt `manifest.json`의 원천 선언 컬럼 vs DuckDB `information_schema.columns` |
| 스키마 변경 차단 | dbt 모델 계약 `contract: enforced: true` + 데이터 테스트 (`dbt build`) |
| 관측 지표 | `prometheus_client`로 Prometheus 지표 기록 (textfile, 선택 시 Pushgateway push) |

```bash
cd level-03-observability-freshness
pip install -r requirements.txt

# 4개 시나리오(fresh / delayed / stale / drift)를 실제 dbt 로 관측하고 기대 판정을 자동 검증
python run.py
# 지표 결과: metrics/week12_observability.prom
```

**(선택) Prometheus + Pushgateway + Grafana 대시보드로 보기** — Docker 필요, 포트 9090/9091/3000 사용

```bash
cd level-03-observability-freshness/observability-stack
docker compose up -d
PUSHGATEWAY_URL=http://localhost:9091 python ../run.py --scenario stale   # 수집 중단 상황을 push
# Prometheus  http://localhost:9090/alerts  → SourceFreshnessError 가 FIRING
# Grafana     http://localhost:3000 (admin/admin) → "Week 12 Cloud ELT Observability" 대시보드
PUSHGATEWAY_URL=http://localhost:9091 python ../run.py --scenario fresh   # 복구 → 알림 해소
docker compose down -v   # 정리
```

> 시나리오는 `_loaded_at`을 "N시간 전"으로 적재해 재현합니다. `sources.yml`의 임계값을 바꾸면 `dbt source freshness` 판정이 실제로 바뀌고, `run.py`가 기대와 다르다고 알려줍니다.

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
  ├─ models/sources.yml              👉 원천 선언 + Freshness SLA(warn 12h / error 24h)
  ├─ models/staging/schema.yml       👉 stg_transactions 모델 계약(contract) + 데이터 테스트
  ├─ 01_freshness_checker.py         👉 실제 `dbt source freshness` 실행 + sources.json 판정 해석
  ├─ 02_schema_drift_contract.py     👉 manifest vs DuckDB 카탈로그 드리프트 감지 + 모델 계약으로 빌드 차단
  ├─ 03_prometheus_metrics.py        👉 관측 결과를 Prometheus 지표로 기록 / Pushgateway push
  ├─ observability-stack/            👉 (선택) Pushgateway + Prometheus 알림 규칙 + Grafana 대시보드
  └─ run.py                          👉 Level 3 통합 실행 러너 (시나리오 4종 자동 검증)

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
* 📄 [sources.yml](./level-03-observability-freshness/models/sources.yml) · [schema.yml](./level-03-observability-freshness/models/staging/schema.yml)
* 📄 [01_freshness_checker.py](./level-03-observability-freshness/01_freshness_checker.py)
* 📄 [02_schema_drift_contract.py](./level-03-observability-freshness/02_schema_drift_contract.py)
* 📄 [03_prometheus_metrics.py](./level-03-observability-freshness/03_prometheus_metrics.py)
* 📁 [observability-stack](./level-03-observability-freshness/observability-stack) (선택, Docker)
* 🚀 **실행 러너:** `python level-03-observability-freshness/run.py` (Level 3 `requirements.txt` 설치 후)

---

## 🔴 Level 4: Month 3 종합 Cloud ELT 프로젝트
* 📁 [level-04-production-e2e](./level-04-production-e2e)
* 🚀 **실행 스크립트:** `bash level-04-production-e2e/run_e2e_cloud_elt.sh`

---

## 🛠️ 실습 과제

1. **[Level 1 과제]** [01_s3_to_staging_loader.py](./level-01-storage-ingest/01_s3_to_staging_loader.py)에 지수 백오프(Exponential Backoff) 재시도 로직을 결합하세요.
2. **[Level 2 과제]** [stg_cloud_sales.sql](./level-02-dbt-transform/models/staging/stg_cloud_sales.sql)에 엔화(`JPY`, 환율 100엔=900원 기준 USD 변환) 지원 케이스를 추가하세요.
3. **[Level 3 과제]** [sources.yml](./level-03-observability-freshness/models/sources.yml)의 `error_after`를 `48h`로 바꾸고 `python run.py`를 실행해 `stale` 시나리오 판정이 `warn`으로 바뀌는 것을 확인한 뒤(러너가 기대와 다르다고 알려줍니다), 원래 값으로 되돌리세요. 이어서 [alert_rules.yml](./level-03-observability-freshness/observability-stack/alert_rules.yml)에 `dbt_schema_drift_columns{kind="new"} > 0`일 때 `severity: info`로 울리는 `NewSourceColumn` 알림 규칙을 추가해 보세요.
4. **[Level 4 종합 미션]** [run_e2e_cloud_elt.sh](./level-04-production-e2e/run_e2e_cloud_elt.sh)를 실행하여 E2E 테스트 통과 로그를 확인하세요.

---

## 🎯 기술 면접 & 실무 Q&A

* **Q: 전통적인 ETL과 모던 데이터 스택의 ELT 방식의 근본적인 차이는 무엇인가요?**
  * **A:** 전통적인 **ETL(Extract-Transform-Load)**은 원천 데이터를 추출한 후 Airflow나 전용 ETL 서버의 메모리/디스크에서 변환(T)을 거쳐 DW에 최종 적재(L)하므로 대용량 처리 시 ETL 서버의 컴퓨팅 병목이 발생합니다. 반면 **ELT(Extract-Load-Transform)**는 원천 데이터를 가공 없이 그대로 클라우드 DW의 Staging 테이블로 고속 적재(EL)한 뒤, **클라우드 DW(BigQuery/Snowflake)의 분산 MPP 쿼리 엔진과 dbt를 활용하여 내부에서 초고속으로 변환(T)**하므로 데이터 파이프라인의 처리 속도와 유연성이 수십 배 향상됩니다.
