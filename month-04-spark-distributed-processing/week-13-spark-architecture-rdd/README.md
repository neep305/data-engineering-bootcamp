# 📂 Week 13: Apache Spark 분산 아키텍처 및 내부 메커니즘 (Spark Architecture & RDD)

> **💡 학습 가이드**  
> 대규모 분산 데이터 처리의 표준인 **Apache Spark**의 내부 런타임 구조, RDD 핵심 연산, 셔플(Shuffle) 원리, Catalyst 최적화 엔진 및 JVM 메모리 모델을 마스터합니다.  
> 본 가이드는 **RDD 기본 분산 연산(Level 1)**부터 **Narrow/Wide Dependency & 셔플 튜닝(Level 2)**, **Catalyst 최적화 & Physical Plan 해석(Level 3)**, **Unified Memory Model & OOM 디버깅(Level 4)**까지 단계별로 체계화되어 있습니다.  
> **모든 레벨에는 실제 독립 실행 가능한 Python 스크립트 및 통합 검증 러너가 제공됩니다.**

---

## 🗺️ 학습 로드맵 & 실습 구성

```
[Level 1: RDD 분산 연산 & 지연 평가 (RDD Basics)]
  ├─ 01_spark_context_rdd_basics.py      👉 순수 분산 RDD 파티셔닝 & Lazy Evaluation
  ├─ 02_rdd_transformations_actions.py  👉 분산 MapReduce의 고전 WordCount & Pair RDD
  └─ 03_rdd_runner.py                    👉 Level 1 통합 실행 러너

[Level 2: 셔플 & 의존성 그래프 (Shuffle & Dependencies)]
  ├─ 01_narrow_vs_wide_dependency.py     👉 Narrow vs Wide Dependency와 Stage 분기
  ├─ 02_shuffle_partition_tuning.py      👉 데이터 규모별 spark.sql.shuffle.partitions 최적화
  └─ 03_dependency_visualizer.py         👉 DAG Scheduler 셔플 경계 시각화

[Level 3: Catalyst 최적화 & 실행 계획 (Catalyst & Physical Plan)]
  ├─ 01_catalyst_logical_plan.py         👉 Catalyst Optimizer 4단계 파이프라인
  ├─ 02_explain_physical_plan.py         👉 df.explain() 및 WholeStageCodegen 해독
  └─ 03_catalyst_runner.py               👉 Level 3 통합 실행 러너

[Level 4: 메모리 아키텍처 & OOM 장애 대응 (Memory & OOM)]
  ├─ 01_spark_memory_architecture.py     👉 Unified Memory Manager (Execution vs Storage)
  ├─ 02_oom_heap_dump_analyzer.py        👉 Driver/Executor OOM 원인 진단 및 해결
  └─ 03_spark_core_master_runner.py      👉 Week 13 전체 실습 마스터 검증 러너
```

---

## 🟢 Level 1: RDD 분산 연산 & 지연 평가
* 📄 [01_spark_context_rdd_basics.py](./level-01-rdd-basics/01_spark_context_rdd_basics.py)
* 📄 [02_rdd_transformations_actions.py](./level-01-rdd-basics/02_rdd_transformations_actions.py)
* 🚀 **실행 러너:** `python level-01-rdd-basics/03_rdd_runner.py`

---

## 🟡 Level 2: 셔플 & 의존성 그래프
* 📄 [01_narrow_vs_wide_dependency.py](./level-02-shuffle-dependencies/01_narrow_vs_wide_dependency.py)
* 📄 [02_shuffle_partition_tuning.py](./level-02-shuffle-dependencies/02_shuffle_partition_tuning.py)
* 📄 [03_dependency_visualizer.py](./level-02-shuffle-dependencies/03_dependency_visualizer.py)

---

## 🟠 Level 3: Catalyst 최적화 & 실행 계획
* 📄 [01_catalyst_logical_plan.py](./level-03-catalyst-optimizer/01_catalyst_logical_plan.py)
* 📄 [02_explain_physical_plan.py](./level-03-catalyst-optimizer/02_explain_physical_plan.py)
* 🚀 **실행 러너:** `python level-03-catalyst-optimizer/03_catalyst_runner.py`

---

## 🔴 Level 4: 메모리 아키텍처 & OOM 장애 대응
* 📄 [01_spark_memory_architecture.py](./level-04-spark-memory-debugging/01_spark_memory_architecture.py)
* 📄 [02_oom_heap_dump_analyzer.py](./level-04-spark-memory-debugging/02_oom_heap_dump_analyzer.py)
* 📄 [03_spark_core_master_runner.py](./level-04-spark-memory-debugging/03_spark_core_master_runner.py)
* 🚀 **통합 실행:** `python level-04-spark-memory-debugging/03_spark_core_master_runner.py`

---

## ⚙️ 실행 환경 설정

> 본 주차의 모든 스크립트는 **실제 PySpark**를 `SparkSession.builder.master("local[*]")`로 구동합니다. (Docker/클러스터 불필요)

```bash
# 1) Java 설치 확인 (Spark 3.5.x는 Java 8/11/17 지원)
java -version

# 2) 의존성 설치
pip install -r requirements.txt

# 3) 실행 예시
python level-01-rdd-basics/03_rdd_runner.py
python level-04-spark-memory-debugging/03_spark_core_master_runner.py   # Week 13 전체 검증
```

- `local[*]`도 실제 Catalyst 옵티마이저 / 실제 셔플 / 실제 `.explain()`이 동작하는 **진짜 Spark**입니다.
- 모든 스크립트에는 `assert` 기반 자가 검증이 포함되어, 학습자가 코드를 수정하다 오류를 내면 즉시 감지됩니다.

---

## 🛠️ 실습 과제

1. **[Level 1 과제]** [01_spark_context_rdd_basics.py](./level-01-rdd-basics/01_spark_context_rdd_basics.py)에 짝수만 필터링한 후 제곱(`x**2`)하여 합산(`sum()`)하는 파이프라인을 작성하세요.
2. **[Level 2 과제]** [02_shuffle_partition_tuning.py](./level-02-shuffle-dependencies/02_shuffle_partition_tuning.py)에서 500GB 데이터셋을 처리할 때 적절한 셔플 파티션 수를 계산하세요.
3. **[Level 3 과제]** [02_explain_physical_plan.py](./level-03-catalyst-optimizer/02_explain_physical_plan.py)를 실행하여 `WholeStageCodegen`과 `Exchange`가 실행 계획에서 의미하는 바를 요약하세요.
4. **[Level 4 과제]** [02_oom_heap_dump_analyzer.py](./level-04-spark-memory-debugging/02_oom_heap_dump_analyzer.py)에서 Driver OOM 방지를 위해 `df.collect()` 대신 배치 단위 스트리밍 저장(`df.write.partitionBy()`)으로 전환하는 이유를 설명하세요.

---

## 🎯 기술 면접 & 실무 Q&A

* **Q: Spark의 지연 평가(Lazy Evaluation)가 분산 쿼리 성능에 중요한 이유는 무엇인가요?**
  * **A:** Spark는 Transformation(`map`, `filter`, `join` 등) 단계에서는 즉시 데이터를 처리하지 않고 연산들의 계보(Lineage DAG)만 구축합니다. 이후 `count()`, `collect()`, `write`와 같은 Action이 호출될 때 Catalyst Optimizer가 전체 DAG를 한 번에 검토하여, 불필요한 컬럼을 사전에 배제하는 **Column Pruning**과 조인 전에 필터링을 먼저 수행하는 **Predicate Pushdown**을 자동 적용함으로써 **네트워크 셔플 데이터양과 메모리 사용량을 수십 배 절감**할 수 있습니다.
