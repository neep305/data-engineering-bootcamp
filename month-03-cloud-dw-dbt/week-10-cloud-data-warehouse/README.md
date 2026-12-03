# 📂 Week 10: 클라우드 데이터 웨어하우스 아키텍처 (BigQuery / Snowflake / Redshift)

> **💡 학습 가이드**  
> 모던 데이터 스택의 두뇌 역할을 하는 **클라우드 데이터 웨어하우스(Cloud DW)**의 핵심 원리와 쿼리 성능/비용 최적화 기법을 학습합니다.  
> 본 가이드는 **파티셔닝 & 클러스터링(Level 1)**부터 **외부 테이블 & COPY INTO 벌크 적재(Level 2)**, **쿼리 스캔 바이트 최적화(Level 3)**, **Time Travel & Zero-Copy Cloning(Level 4)**까지 단계별로 체계화되어 있습니다.  
> **각 레벨은 2개의 실제 SQL 스크립트와 이를 실행하는 통합 러너(run.py)로 구성됩니다.**

---

## ⚙️ 환경 설정 (실제 계정 필요) — 반드시 먼저 읽으세요

> **⚠️ 이 주차는 커리큘럼 전체에서 "로컬에서 자체 검증이 불가능한 유일한 주차"입니다.**
>
> Spark/Kafka/Airflow/dbt 등 다른 주차는 무료 로컬 Docker 도구로 실제 실행을 검증할 수
> 있지만, **BigQuery 와 Snowflake 는 상용 클라우드 서비스**이며 신뢰할 수 있는 무료 로컬
> 에뮬레이터가 없습니다. 따라서 이 주차의 `run.py` 는 **학습자 본인의 무료 계정**에 연결하여
> 실행해야 하며, **실행 검증은 학습자 본인의 책임**입니다.
> (자격 증명이 없으면 각 스크립트는 크래시(스택 트레이스) 없이 친절한 안내 메시지를 출력하고 종료합니다.)

### 레벨별 대상 플랫폼

| 레벨 | 주제 | 대상 플랫폼 | 필요 커넥터 |
|------|------|-------------|-------------|
| Level 1 | 파티셔닝 & 클러스터링 | **BigQuery** | `google-cloud-bigquery` |
| Level 2 | 외부 테이블 & COPY INTO | **Snowflake** | `snowflake-connector-python` |
| Level 3 | 쿼리 비용 최적화 | **BigQuery** | `google-cloud-bigquery` |
| Level 4 | Time Travel & Zero-Copy Clone | **Snowflake** | `snowflake-connector-python` |

### 0) 의존성 설치

```bash
pip install -r month-03-cloud-dw-dbt/week-10-cloud-data-warehouse/requirements.txt
```

### 1) Snowflake 무료 트라이얼 (Level 2, 4)

1. https://signup.snowflake.com 에서 30일 무료 트라이얼 계정 생성 (신용카드 불필요, 소액 크레딧 제공).
2. 웹 UI(Snowsight)에서 실습용 데이터베이스와 웨어하우스를 만들거나 기본 제공 `COMPUTE_WH` 사용.
3. 아래 환경 변수를 셸에 설정:

```bash
export SNOWFLAKE_ACCOUNT="ab12345.ap-northeast-2.aws"   # 계정 식별자(리전 포함)
export SNOWFLAKE_USER="your_user"
export SNOWFLAKE_PASSWORD="your_password"
export SNOWFLAKE_WAREHOUSE="COMPUTE_WH"
export SNOWFLAKE_DATABASE="WEEK10_DW_LAB"
export SNOWFLAKE_SCHEMA="PUBLIC"     # 선택 (기본값 PUBLIC)
export SNOWFLAKE_ROLE="SYSADMIN"     # 선택
```

> **참고 (Level 2):** 외부 테이블/스테이지 실습은 학습자 소유의 S3/GCS/Azure 버킷과
> Storage Integration 이 있어야 실제 데이터가 조회/적재됩니다. `01_external_table_ddl.sql`
> 의 `URL` 과 `STORAGE_INTEGRATION` 을 본인 버킷으로 수정하세요. 버킷이 없다면 SQL 구문
> 자체(외부 테이블/COPY INTO)를 읽고 이해하는 것으로 대체할 수 있습니다.

### 2) Google Cloud + BigQuery (Level 1, 3)

1. https://console.cloud.google.com 에서 무료 등급 프로젝트 생성 (매월 첫 1 TiB 쿼리 스캔 무료).
2. BigQuery API 활성화 후, 실습용 **데이터셋**을 하나 생성 (예: `week10_dw_lab`).
3. IAM 에서 **서비스 계정**을 만들고 JSON 키를 발급받아 로컬에 저장.
4. 아래 환경 변수를 셸에 설정:

```bash
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/service-account.json"
export BQ_PROJECT_ID="your-gcp-project-id"
export BQ_DATASET="week10_dw_lab"
```

### 3) 실행

```bash
python month-03-cloud-dw-dbt/week-10-cloud-data-warehouse/level-01-partition-cluster/run.py   # BigQuery
python month-03-cloud-dw-dbt/week-10-cloud-data-warehouse/level-02-external-tables-load/run.py # Snowflake
python month-03-cloud-dw-dbt/week-10-cloud-data-warehouse/level-03-cost-optimization/run.py    # BigQuery (+오프라인 추정기)
python month-03-cloud-dw-dbt/week-10-cloud-data-warehouse/level-04-time-travel-cloning/run.py   # Snowflake
```

> **💡 Level 3 오프라인 비용 추정기:** Level 3 의 `run.py` 앞부분에는 **자격 증명 없이도
> 동작하는 순수 파이썬 비용 추정기**(스캔 바이트 → USD 환산)가 포함되어 있습니다. 이 부분은
> 실제 연결 없이 항상 실행되며, 뒤이은 라이브 Dry Run 부분만 BigQuery 자격 증명을 필요로 합니다.

### 💰 비용 안전 수칙 (중요)

- **Snowflake:** 트라이얼 크레딧은 유한합니다. 실습 후 웨어하우스를 **SUSPEND** 하거나
  `AUTO_SUSPEND` 를 짧게(예: 60초) 설정해 유휴 과금을 막으세요. 실습이 끝난 테이블은
  삭제하고, 필요 없으면 트라이얼 계정을 종료하세요.
- **BigQuery:** 무료 스캔 한도(월 1 TiB)가 넉넉하지만, **대용량 테이블에 `SELECT *`** 를
  실행하면 스캔 바이트가 급증합니다. 본 실습은 실행 대신 **Dry Run**(과금 없음)으로 스캔
  예상 바이트를 확인하도록 설계했습니다. 콘솔에서 **쿼리 예산 알림/최대 스캔 바이트 제한**을
  설정해 두는 것을 권장합니다.

---

## 🗺️ 학습 로드맵 & 실습 구성

```
[Level 1: 파티셔닝 & 클러스터링 (Partitioning & Clustering)]  — BigQuery
  ├─ 01_partition_clustering_ddl.sql 👉 PARTITION BY / CLUSTER BY 테이블 DDL
  ├─ 02_partition_pruning_test.sql   👉 Dry Run 스캔 바이트 비교로 Pruning 효과 검증
  └─ run.py                          👉 Level 1 통합 실행 러너 (BigQuery)

[Level 2: 외부 테이블 & 벌크 로드 (External Tables & Bulk Load)]  — Snowflake
  ├─ 01_external_table_ddl.sql       👉 S3/GCS 스테이지 위 External Table (스키마-온-리드)
  ├─ 02_copy_into_bulk_load.sql      👉 COPY INTO 고속 벌크 적재
  └─ run.py                          👉 Level 2 통합 실행 러너 (Snowflake)

[Level 3: 쿼리 비용 최적화 (Cost Optimization)]  — BigQuery
  ├─ 01_query_cost_anti_patterns.sql 👉 SELECT *, 파티션 좌변 가공 등 비용 폭탄 안티패턴
  ├─ 02_cost_optimized_query.sql     👉 필요 컬럼 한정 + 파티션 Pruning 최적 쿼리
  └─ run.py                          👉 Level 3 러너 (오프라인 비용 추정기 + 라이브 Dry Run)

[Level 4: 데이터 복구 및 복제 (Time Travel & Zero-Copy Clone)]  — Snowflake
  ├─ 01_time_travel_undrop.sql       👉 AT/BEFORE 시점 조회 및 UNDROP 복구
  ├─ 02_zero_copy_clone_testing.sql  👉 메타데이터 포인터 공유 기반 스토리지 비용 0원 CLONE
  └─ run.py                          👉 Level 4 통합 실행 러너 (Snowflake)
```

---

## 🟢 Level 1: 파티셔닝 & 클러스터링 (BigQuery)
* 📄 [01_partition_clustering_ddl.sql](./level-01-partition-cluster/01_partition_clustering_ddl.sql)
* 📄 [02_partition_pruning_test.sql](./level-01-partition-cluster/02_partition_pruning_test.sql)
* 🚀 **실행 러너:** `python level-01-partition-cluster/run.py`

---

## 🟡 Level 2: 외부 테이블 & 벌크 로드 (Snowflake)
* 📄 [01_external_table_ddl.sql](./level-02-external-tables-load/01_external_table_ddl.sql)
* 📄 [02_copy_into_bulk_load.sql](./level-02-external-tables-load/02_copy_into_bulk_load.sql)
* 🚀 **실행 러너:** `python level-02-external-tables-load/run.py`

---

## 🟠 Level 3: 쿼리 비용 최적화 (BigQuery)
* 📄 [01_query_cost_anti_patterns.sql](./level-03-cost-optimization/01_query_cost_anti_patterns.sql)
* 📄 [02_cost_optimized_query.sql](./level-03-cost-optimization/02_cost_optimized_query.sql)
* 🚀 **실행 러너:** `python level-03-cost-optimization/run.py`

---

## 🔴 Level 4: 데이터 복구 및 복제 (Snowflake)
* 📄 [01_time_travel_undrop.sql](./level-04-time-travel-cloning/01_time_travel_undrop.sql)
* 📄 [02_zero_copy_clone_testing.sql](./level-04-time-travel-cloning/02_zero_copy_clone_testing.sql)
* 🚀 **실행 러너:** `python level-04-time-travel-cloning/run.py`

---

## 🛠️ 실습 과제

1. **[Level 1 과제]** [01_partition_clustering_ddl.sql](./level-01-partition-cluster/01_partition_clustering_ddl.sql)에서 고객 ID(`user_id`)와 이벤트 종류(`event_type`)를 복합 클러스터링 키로 확장하세요.
2. **[Level 2 과제]** [02_copy_into_bulk_load.sql](./level-02-external-tables-load/02_copy_into_bulk_load.sql)에 이미 적재된 파일의 중복 적재를 방지하는 파일 체크섬 검증 조건을 추가하세요.
3. **[Level 3 과제]** [02_cost_optimized_query.sql](./level-03-cost-optimization/02_cost_optimized_query.sql)을 실행하여 파티션 Pruning 적용 시 스캔 대상 행 수가 얼마나 감소하는지 비교하세요.
4. **[Level 4 과제]** Snowflake의 Zero-Copy Clone이 스토리지 비용을 발생시키지 않는 내부 아키텍처 원리를 메타데이터 포인터 관점에서 서술하세요.

---

## 🎯 기술 면접 & 실무 Q&A

* **Q: BigQuery나 Snowflake에서 Partitioning과 Clustering의 차이점은 무엇인가요?**
  * **A:** **파티셔닝(Partitioning)**은 주로 날짜/시간 또는 정수 범위를 기준으로 데이터를 물리적인 세그먼트 단위로 분할하여 조건절에 맞지 않는 파티션 전체를 읽지 않고 건너뛰는(Pruning) 기능입니다. **클러스터링(Clustering)**은 각 파티션 내부에서 특정 컬럼(예: user_id, country) 값 기준으로 데이터를 정렬 보관하여, 파티션 내에서도 불필요한 마이크로 파티션 블록 I/O를 추가로 줄여주는 정밀 필터링 기술입니다.
