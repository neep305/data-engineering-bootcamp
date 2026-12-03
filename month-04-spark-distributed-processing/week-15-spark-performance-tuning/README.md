# 📂 Week 15: Spark 성능 튜닝 및 대규모 클러스터 최적화 (Spark Performance Tuning)

> **💡 학습 가이드**  
> 테라바이트/페타바이트급 분산 환경에서 발생하는 **데이터 스큐(Data Skew), 조인 셔플 병목, 파티션 분산 전략 및 Adaptive Query Execution (AQE)**을 마스터합니다.  
> 본 가이드는 **스큐 감지 & Salting(소금치기) 기법(Level 1)**부터 **Broadcast Hash Join vs Sort-Merge Join(Level 2)**, **repartition vs coalesce & Bucketing(Level 3)**, **AQE 런타임 최적화 & DPP(Level 4)**까지 단계별로 체계화되어 있습니다.  
> **모든 레벨에는 실제 동작하는 독립 실행형 파이썬 스크립트 및 통합 검증 러너가 제공됩니다.**

---

## 🗺️ 학습 로드맵 & 실습 구성

```
[Level 1: 데이터 스큐 & Salting (Data Skew & Salting)]
  ├─ 01_data_skew_detector.py        👉 파티션별 표준편차 분석 및 지연 태스크(Straggler) 진단
  ├─ 02_salting_skew_resolver.py     👉 Salt Key 주입을 통한 쏠림 키 2단계 분산 집계
  └─ 03_skew_runner.py               👉 Level 1 통합 실행 러너

[Level 2: 조인 최적화 (Join Optimization)]
  ├─ 01_broadcast_hash_join.py       👉 broadcast()를 통한 셔플 교환(0 bytes) 완전 제거
  ├─ 02_sort_merge_join_analysis.py  👉 대용량 SMJ 3단계(Shuffle-Sort-Merge) 오버헤드 분석
  └─ 03_join_runner.py               👉 Level 2 통합 실행 러너

[Level 3: 파티션 축소 & 버케팅 (Partitioning & Bucketing)]
  ├─ 01_repartition_vs_coalesce.py   👉 Full Shuffle vs Partition Merge 성능 비교
  ├─ 02_bucketing_table_writer.py    👉 bucketBy() 사전 버케팅을 통한 셔플 회피
  └─ 03_partition_runner.py          👉 Level 3 통합 실행 러너

[Level 4: 적응형 쿼리 실행 & DPP (AQE & DPP)]
  ├─ 01_aqe_skew_coalesce_sim.py     👉 AQE 3대 동적 최적화 (Coalesce, BHJ 전환, Skew 분할)
  ├─ 02_dynamic_partition_pruning.py 👉 DPP를 통한 차원-팩트 조인 I/O 75% 절감
  └─ 03_tuning_master_runner.py      👉 Week 15 전체 실습 마스터 검증 러너
```

---

## 🟢 Level 1: 데이터 스큐 & Salting
* 📄 [01_data_skew_detector.py](./level-01-data-skew-salting/01_data_skew_detector.py)
* 📄 [02_salting_skew_resolver.py](./level-01-data-skew-salting/02_salting_skew_resolver.py)
* 🚀 **실행 러너:** `python level-01-data-skew-salting/03_skew_runner.py`

---

## 🟡 Level 2: 조인 최적화
* 📄 [01_broadcast_hash_join.py](./level-02-join-optimization/01_broadcast_hash_join.py)
* 📄 [02_sort_merge_join_analysis.py](./level-02-join-optimization/02_sort_merge_join_analysis.py)
* 🚀 **실행 러너:** `python level-02-join-optimization/03_join_runner.py`

---

## 🟠 Level 3: 파티션 축소 & 버케팅
* 📄 [01_repartition_vs_coalesce.py](./level-03-partition-strategy/01_repartition_vs_coalesce.py)
* 📄 [02_bucketing_table_writer.py](./level-03-partition-strategy/02_bucketing_table_writer.py)
* 🚀 **실행 러너:** `python level-03-partition-strategy/03_partition_runner.py`

---

## 🔴 Level 4: 적응형 쿼리 실행 & DPP
* 📄 [01_aqe_skew_coalesce_sim.py](./level-04-adaptive-query-execution/01_aqe_skew_coalesce_sim.py)
* 📄 [02_dynamic_partition_pruning.py](./level-04-adaptive-query-execution/02_dynamic_partition_pruning.py)
* 📄 [03_tuning_master_runner.py](./level-04-adaptive-query-execution/03_tuning_master_runner.py)
* 🚀 **통합 실행:** `python level-04-adaptive-query-execution/03_tuning_master_runner.py`

---

## ⚙️ 실행 환경 설정

> 본 주차의 모든 스크립트는 **실제 PySpark**를 `SparkSession.builder.master("local[*]")`로 구동합니다. (Docker/클러스터 불필요)
> `local[*]`에서도 실제 셔플/브로드캐스트 조인/버케팅/AQE/DPP가 동작하며 `.explain()`으로 계획을 직접 확인합니다.

```bash
# 1) Java 설치 확인 (Spark 3.5.x는 Java 8/11/17 지원)
java -version

# 2) 의존성 설치
pip install -r requirements.txt

# 3) 실행 예시
python level-01-data-skew-salting/03_skew_runner.py
python level-04-adaptive-query-execution/03_tuning_master_runner.py   # Week 15 전체 검증
```

- 모든 스크립트에는 `assert` 기반 자가 검증이 포함되어, 스큐 비율/셔플 제거/파티션 수 등을 실측으로 확인합니다.

---

## 🛠️ 실습 과제

1. **[Level 1 과제]** [02_salting_skew_resolver.py](./level-01-data-skew-salting/02_salting_skew_resolver.py)에서 `salt_factor`를 10으로 늘려 10개의 파티션으로 더 잘게 쪼개어 집계하도록 수정하세요.
2. **[Level 2 과제]** [01_broadcast_hash_join.py](./level-02-join-optimization/01_broadcast_hash_join.py)에서 브로드캐스트 대상 테이블이 드라이버 메모리보다 클 때 발생하는 Driver OOM 위험성을 서술하세요.
3. **[Level 3 과제]** [01_repartition_vs_coalesce.py](./level-03-partition-strategy/01_repartition_vs_coalesce.py)를 실행하여 파티션을 10개에서 100개로 늘릴 때 `coalesce`를 쓰면 안 되는 이유를 확인하세요.
4. **[Level 4 과제]** Spark 3.0의 Adaptive Query Execution(AQE)이 활성화되었을 때 런타임에 셔플 파티션 수를 동적으로 조정하는 원리를 정리하세요.

---

## 🎯 기술 면접 & 실무 Q&A

* **Q: Spark 작업 중 99%의 태스크는 1분 만에 끝나는데, 마지막 1개 태스크만 1시간 동안 끝나지 않는 현상(Straggler)의 원인과 해결책은?**
  * **A:** 이 현상의 99%는 **데이터 스큐(Data Skew)** 때문입니다. Null 값이 많거나 특정 파퓰러 키(예: 이벤트 봇 계정, 대형 셀러 ID)로 인해 해당 키를 담당하는 단 1개의 파티션에 수천만 건의 데이터가 몰려 단일 태스크/익스큐터에 극심한 연산 부하 및 GC 병목이 발생합니다. 해결책으로는 **1) 임의의 난수를 키에 붙여 분산 집계하는 Salting 기법**, **2) spark.sql.adaptive.skewJoin.enabled=true (AQE 스큐 조인)** 활성화, **3) 소형 테이블과의 조인 시 Broadcast Hash Join 강제** 등이 있습니다.
