# 📂 Week 22: 오픈 테이블 포맷 및 데이터 레이크하우스 거버넌스 (Iceberg & Delta Lake)

> **💡 학습 가이드**  
> 모던 데이터 아키텍처의 핵심인 **오픈 테이블 포맷(Delta Lake / Apache Iceberg)**의 내부 트랜잭션 로그, 낙관적 동시성 제어(OCC), **타임 트래블(Time Travel)**, 파일 병합(OPTIMIZE) 및 **Z-Order 클러스터링**, OpenLineage 기반 거버넌스를 마스터합니다.  
> 본 가이드는 **ACID 트랜잭션 & 메타데이터 로그(Level 1)**부터 **스키마 진화 & 타임 트래블(Level 2)**, **소형 파일 병합 & Z-Order(Level 3)**, **OpenLineage & PII 마스킹 거버넌스(Level 4)**까지 단계별로 체계화되어 있습니다.  
> **Level 1~3은 실제 Delta Lake(`delta-spark` 3.2.0 + PySpark 3.5.1, `local[*]`)로 테이블을 만들고 `_delta_log`를 직접 열어 봅니다.** 모든 스크립트에는 `assert` 기반 자가 검증이 포함되어 있습니다. Level 4(거버넌스)는 순수 Python 예제입니다.

---

## 🗺️ 학습 로드맵 & 실습 구성

```
[Level 1: 레이크하우스 ACID & 메타데이터 (Lakehouse ACID & Log)]
  ├─ 01_lakehouse_acid_transactions.py  👉 실패한 쓰기의 원자성 + 실제 OCC 충돌(ConcurrentDeleteReadException) & 재시도
  ├─ 02_snapshot_commit_log.py         👉 실제 _delta_log/*.json 해부 및 로그 리플레이(add/remove)
  └─ 03_lakehouse_runner.py             👉 Level 1 통합 실행 러너

[Level 2: 스키마 진화 & 타임 트래블 (Evolution & Time Travel)]
  ├─ 01_schema_evolution_add_column.py 👉 Schema Enforcement 거부 → mergeSchema=true 컬럼 확장
  ├─ 02_time_travel_historical_query.py 👉 VERSION AS OF / timestampAsOf / RESTORE / VACUUM 후 타임 트래블 실패
  └─ 03_schema_evolution_runner.py     👉 Level 2 통합 실행 러너

[Level 3: 파일 최적화 & Z-Order (Compaction & Z-Order)]
  ├─ 01_small_file_compaction.py       👉 30개 마이크로배치 소형 파일을 OPTIMIZE 로 병합
  ├─ 02_z_order_clustering.py          👉 무작위 vs 선형 정렬 vs ZORDER BY 의 파일 스킵률 비교
  └─ 03_compaction_runner.py           👉 Level 3 통합 실행 러너

[Level 4: 데이터 거버넌스 & 카탈로그 (Governance & Lineage)]
  ├─ 01_openlineage_spec.json          👉 OpenLineage 표준 파이프라인 리니지 명세
  ├─ 02_governance_data_catalog.py     👉 역할 기반 접근 제어(RBAC) 및 PII 마스킹
  └─ 03_governance_master_runner.py    👉 Week 22 전체 실습 마스터 검증 러너
```

---

## 🟢 Level 1: 레이크하우스 ACID & 메타데이터
* 📄 [01_lakehouse_acid_transactions.py](./level-01-lakehouse-acid/01_lakehouse_acid_transactions.py)
* 📄 [02_snapshot_commit_log.py](./level-01-lakehouse-acid/02_snapshot_commit_log.py)
* 🚀 **실행 러너:** `python level-01-lakehouse-acid/03_lakehouse_runner.py`

---

## 🟡 Level 2: 스키마 진화 & 타임 트래블
* 📄 [01_schema_evolution_add_column.py](./level-02-timetravel-evolution/01_schema_evolution_add_column.py)
* 📄 [02_time_travel_historical_query.py](./level-02-timetravel-evolution/02_time_travel_historical_query.py)
* 🚀 **실행 러너:** `python level-02-timetravel-evolution/03_schema_evolution_runner.py`

---

## 🟠 Level 3: 파일 최적화 & Z-Order
* 📄 [01_small_file_compaction.py](./level-03-lake-optimization/01_small_file_compaction.py)
* 📄 [02_z_order_clustering.py](./level-03-lake-optimization/02_z_order_clustering.py)
* 🚀 **실행 러너:** `python level-03-lake-optimization/03_compaction_runner.py`

---

## 🔴 Level 4: 데이터 거버넌스 & 카탈로그
* 📄 [01_openlineage_spec.json](./level-04-data-governance/01_openlineage_spec.json)
* 📄 [02_governance_data_catalog.py](./level-04-data-governance/02_governance_data_catalog.py)
* 📄 [03_governance_master_runner.py](./level-04-data-governance/03_governance_master_runner.py)
* 🚀 **통합 실행:** `python level-04-data-governance/03_governance_master_runner.py`

---

## ⚙️ 실행 환경 설정

> Level 1~3의 모든 스크립트는 **실제 PySpark + Delta Lake**를 `local[*]`로 구동합니다. (Docker/클러스터/클라우드 계정 불필요)
> 공용 헬퍼 [lakehouse_common.py](./lakehouse_common.py)가 Delta 확장이 켜진 SparkSession을 만들고, `_delta_log` 리플레이 유틸리티를 제공합니다.

```bash
# 1) Java 확인 (Spark 3.5.x 권장: Java 17, Java 8/11도 지원)
java -version

# 2) 격리된 가상환경 + 의존성 설치 (PySpark 3.5.1은 Python 3.9~3.11 권장)
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 3) 실행 (week-22 디렉터리에서)
python level-01-lakehouse-acid/03_lakehouse_runner.py
python level-04-data-governance/03_governance_master_runner.py   # Week 22 전체 검증 (실패 시 exit 1)
```

- 최초 실행 시 `configure_spark_with_delta_pip()`가 Maven Central에서 `io.delta:delta-spark_2.12:3.2.0` JAR를 `~/.ivy2`로 내려받습니다. (이후 캐시 사용)
- 실습 테이블은 일회용 디렉터리 **`/tmp/week22_lakehouse`**(환경변수 `WEEK22_LAKEHOUSE_DIR`로 변경 가능) 아래에 만들어지며, 각 스크립트는 시작할 때 **자기 테이블 디렉터리만 삭제 후 재생성**합니다. 다른 데이터가 있는 경로를 지정하지 마세요.
- `lakehouse_common.py`는 VACUUM 데모를 위해 `spark.databricks.delta.retentionDurationCheck.enabled=false`를 설정합니다. **운영 환경에서는 절대 끄지 마세요.**
- Level 1-01의 OCC 충돌은 파일 기반 배리어 UDF로 "Job A가 v1 스냅샷을 읽은 뒤 Job B가 먼저 커밋"하는 상황을 매번 재현합니다.

---

## 🛠️ 실습 과제

1. **[Level 1 과제]** [01_lakehouse_acid_transactions.py](./level-01-lakehouse-acid/01_lakehouse_acid_transactions.py)의 `run_with_retry()`는 고정 대기 후 재시도합니다. 이를 **지수 백오프 + 지터(jitter)**로 바꾸고, Job B를 `DELETE` 대신 같은 파일을 건드리지 않는 blind `append`로 바꾸면 충돌이 사라지는 이유를 확인하세요.
2. **[Level 2 과제]** [02_time_travel_historical_query.py](./level-02-timetravel-evolution/02_time_travel_historical_query.py)를 실행해 `VACUUM ... RETAIN 0 HOURS` 후 `VERSION AS OF 1` 조회가 실패하는 것을 확인하고, 운영에서 VACUUM 보존 기간(기본 7일)을 정할 때 주의점을 서술하세요.
3. **[Level 3 과제]** [01_small_file_compaction.py](./level-03-lake-optimization/01_small_file_compaction.py)에서 OPTIMIZE 커밋의 `dataChange=false`를 `_delta_log`에서 확인하고, 스트리밍 인제스천 후 주기적으로 `OPTIMIZE`를 배치 작업으로 예약해야 하는 이유를 분석하세요.
4. **[Level 4 과제]** [02_governance_data_catalog.py](./level-04-data-governance/02_governance_data_catalog.py)를 실행하여 PII 마스킹 정책이 정상 적용되는지 확인하세요.

---

## 🎯 기술 면접 & 실무 Q&A

* **Q: 데이터 레이크(S3/HDFS) 환경에서 전통적인 Parquet 파일 저장 방식 대신 Delta Lake 또는 Apache Iceberg와 같은 오픈 테이블 포맷을 도입하는 핵심 이유는?**
  * **A:** 순수 Parquet 데이터 레이크는 1) 쓰기 중 장애 시 부분 기록된 쓰레기 파일이 남아 읽기 정합성을 깨뜨리고, 2) UPDATE/DELETE/MERGE 수정이 불가능하며 전체 파티션을 재작성해야 하고, 3) 수천 개의 파티션을 스캔할 때 S3의 `LIST` API 호출 비용과 지연시간이 막대합니다. 반면 **Delta Lake / Iceberg는 ACID 트랜잭션 로그를 통해 원자적 쓰기(Atomic Commit), 메타데이터 통계 기반 초고속 파일 스킵(Pruning), 멱등적 `MERGE INTO`, 롤백 및 타임 트래블(Time Travel)**을 지원하여 분산 스토리지를 엔터프라이즈 DW 수준으로 격상시킵니다.
