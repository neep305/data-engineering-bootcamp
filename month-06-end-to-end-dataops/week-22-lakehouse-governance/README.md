# 📂 Week 22: 오픈 테이블 포맷 및 데이터 레이크하우스 거버넌스 (Iceberg & Delta Lake)

> **💡 학습 가이드**  
> 모던 데이터 아키텍처의 핵심인 **오픈 테이블 포맷(Delta Lake / Apache Iceberg)**의 내부 트랜잭션 로그, 낙관적 동시성 제어(OCC), **타임 트래블(Time Travel)**, 파일 병합(OPTIMIZE) 및 **Z-Order 클러스터링**, OpenLineage 기반 거버넌스를 마스터합니다.  
> 본 가이드는 **ACID 트랜잭션 & 메타데이터 로그(Level 1)**부터 **스키마 진화 & 타임 트래블(Level 2)**, **소형 파일 병합 & Z-Order(Level 3)**, **OpenLineage & PII 마스킹 거버넌스(Level 4)**까지 단계별로 체계화되어 있습니다.  
> **모든 레벨에는 실제 동작하는 독립 실행형 파이썬 스크립트 및 통합 검증 러너가 제공됩니다.**

---

## 🗺️ 학습 로드맵 & 실습 구성

```
[Level 1: 레이크하우스 ACID & 메타데이터 (Lakehouse ACID & Log)]
  ├─ 01_lakehouse_acid_transactions.py  👉 낙관적 동시성 제어(OCC) 및 원자적 커밋
  ├─ 02_snapshot_commit_log.py         👉 _delta_log/00000.json 커밋 로그 구조 시뮬레이션
  └─ 03_lakehouse_runner.py             👉 Level 1 통합 실행 러너

[Level 2: 스키마 진화 & 타임 트래블 (Evolution & Time Travel)]
  ├─ 01_schema_evolution_add_column.py 👉 mergeSchema=true 기반 컬럼 확장 자동 병합
  ├─ 02_time_travel_historical_query.py 👉 VERSION AS OF 및 RESTORE 과거 시점 복원
  └─ 03_schema_evolution_runner.py     👉 Level 2 통합 실행 러너

[Level 3: 파일 최적화 & Z-Order (Compaction & Z-Order)]
  ├─ 01_small_file_compaction.py       👉 소형 스트리밍 파일을 128MB 대형 Parquet로 병합
  ├─ 02_z_order_clustering.py          👉 다차원 Z-Curve 클러스터링을 통한 Data Skipping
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

## 🛠️ 실습 과제

1. **[Level 1 과제]** [01_lakehouse_acid_transactions.py](./level-01-lakehouse-acid/01_lakehouse_acid_transactions.py)에서 두 개의 트랜잭션이 충돌했을 때 지수 백오프로 재시도하는 재시도 루프를 구현하세요.
2. **[Level 2 과제]** [02_time_travel_historical_query.py](./level-02-timetravel-evolution/02_time_travel_historical_query.py)에서 VACUUM 명령어로 7일 이전의 과거 스냅샷 파일을 영구 삭제할 때 주의점을 서술하세요.
3. **[Level 3 과제]** [01_small_file_compaction.py](./level-03-lake-optimization/01_small_file_compaction.py)에서 스트리밍 인제스천 후 주기적으로 `OPTIMIZE`를 배치 작업으로 예약해야 하는 이유를 분석하세요.
4. **[Level 4 과제]** [02_governance_data_catalog.py](./level-04-data-governance/02_governance_data_catalog.py)를 실행하여 PII 마스킹 정책이 정상 적용되는지 확인하세요.

---

## 🎯 기술 면접 & 실무 Q&A

* **Q: 데이터 레이크(S3/HDFS) 환경에서 전통적인 Parquet 파일 저장 방식 대신 Delta Lake 또는 Apache Iceberg와 같은 오픈 테이블 포맷을 도입하는 핵심 이유는?**
  * **A:** 순수 Parquet 데이터 레이크는 1) 쓰기 중 장애 시 부분 기록된 쓰레기 파일이 남아 읽기 정합성을 깨뜨리고, 2) UPDATE/DELETE/MERGE 수정이 불가능하며 전체 파티션을 재작성해야 하고, 3) 수천 개의 파티션을 스캔할 때 S3의 `LIST` API 호출 비용과 지연시간이 막대합니다. 반면 **Delta Lake / Iceberg는 ACID 트랜잭션 로그를 통해 원자적 쓰기(Atomic Commit), 메타데이터 통계 기반 초고속 파일 스킵(Pruning), 멱등적 `MERGE INTO`, 롤백 및 타임 트래블(Time Travel)**을 지원하여 분산 스토리지를 엔터프라이즈 DW 수준으로 격상시킵니다.
