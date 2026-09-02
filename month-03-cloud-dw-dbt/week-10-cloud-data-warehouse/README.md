# 📂 Week 10: 클라우드 데이터 웨어하우스 아키텍처 (BigQuery / Snowflake / Redshift)

> **💡 학습 가이드**  
> 모던 데이터 스택의 두뇌 역할을 하는 **클라우드 데이터 웨어하우스(Cloud DW)**의 핵심 원리와 쿼리 성능/비용 최적화 기법을 학습합니다.  
> 본 가이드는 **파티셔닝 & 클러스터링(Level 1)**부터 **외부 테이블 & COPY INTO 벌크 적재(Level 2)**, **쿼리 스캔 바이트 최적화(Level 3)**, **Time Travel & Zero-Copy Cloning(Level 4)**까지 단계별로 체계화되어 있습니다.  
> **모든 레벨에는 각각 3개씩, 총 12개의 실제 독립 실행 가능한 SQL 스크립트 및 통합 검증 러너가 제공됩니다.**

---

## 🗺️ 학습 로드맵 & 실습 구성

```
[Level 1: 파티셔닝 & 클러스터링 (Partitioning & Clustering)]
  ├─ 01_partition_clustering_ddl.sql 👉 일자별 파티션 및 다중 컬럼 클러스터링 DDL
  ├─ 02_partition_pruning_test.sql   👉 Partition Pruning을 통한 불필요 스캔 차단 검증
  └─ run.py                          👉 Level 1 통합 실행 러너

[Level 2: 외부 테이블 & 벌크 로드 (External Tables & Bulk Load)]
  ├─ 01_external_table_ddl.sql       👉 S3/GCS 파케이 파일을 직접 쿼리하는 External Table
  ├─ 02_copy_into_bulk_load.sql      👉 COPY INTO 고속 벌크 마트 복제
  └─ run.py                          👉 Level 2 통합 실행 러너

[Level 3: 쿼리 비용 최적화 (Cost & Slot Optimization)]
  ├─ 01_query_cost_anti_patterns.sql 👉 SELECT *, 파티션 좌변 가공 등 비용 폭탄 안티패턴
  ├─ 02_cost_optimized_query.sql     👉 필요 컬럼 한정 및 바이트 스캔 90% 절감 최적 쿼리
  └─ run.py                          👉 Level 3 통합 실행 러너

[Level 4: 데이터 복구 및 복제 (Time Travel & Zero-Copy Clone)]
  ├─ 01_time_travel_undrop.sql       👉 AT/BEFORE 타임스탬프 시점 조회 및 UNDROP 복구
  ├─ 02_zero_copy_clone_testing.sql  👉 메타데이터 포인터 공유 기반 스토리지 비용 0원 CLONE
  └─ run.py                          👉 Level 4 통합 실행 러너
```

---

## 🟢 Level 1: 파티셔닝 & 클러스터링
* 📄 [01_partition_clustering_ddl.sql](./level-01-partition-cluster/01_partition_clustering_ddl.sql)
* 📄 [02_partition_pruning_test.sql](./level-01-partition-cluster/02_partition_pruning_test.sql)
* 🚀 **실행 러너:** `python level-01-partition-cluster/run.py`

---

## 🟡 Level 2: 외부 테이블 & 벌크 로드
* 📄 [01_external_table_ddl.sql](./level-02-external-tables-load/01_external_table_ddl.sql)
* 📄 [02_copy_into_bulk_load.sql](./level-02-external-tables-load/02_copy_into_bulk_load.sql)
* 🚀 **실행 러너:** `python level-02-external-tables-load/run.py`

---

## 🟠 Level 3: 쿼리 비용 최적화
* 📄 [01_query_cost_anti_patterns.sql](./level-03-cost-optimization/01_query_cost_anti_patterns.sql)
* 📄 [02_cost_optimized_query.sql](./level-03-cost-optimization/02_cost_optimized_query.sql)
* 🚀 **실행 러너:** `python level-03-cost-optimization/run.py`

---

## 🔴 Level 4: 데이터 복구 및 복제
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
