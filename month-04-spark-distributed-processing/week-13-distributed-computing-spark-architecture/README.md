# 📂 Week 13: 분산 컴퓨팅 기초 & Spark 아키텍처

---

## 1. 🎯 학습 목표
* HDFS 및 클라우드 객체 스토리지 기반 분산 파일 시스템의 블록 저장 원리를 이해합니다.
* MapReduce의 동작 원리와 디스크 I/O 병목 한계를 파악하고, Apache Spark의 인메모리(In-Memory) 연산 패러다임을 습득합니다.
* Spark 클러스터 구성 요소(Driver, Executor, Cluster Manager, DAG Scheduler)와 Narrow/Wide Dependency 및 Shuffling의 물리적 동작을 마스터합니다.

---

## 2. 📖 핵심 개념 요약

### 1) Spark Cluster Architecture
* **Driver Program:** `SparkSession`을 생성하고 사용자의 코드를 분석하여 DAG(Directed Acyclic Graph) 실행 계획을 수립하고 Executor에 Task를 분배합니다.
* **Cluster Manager:** 클러스터 리소스(YARN, Kubernetes, Standalone)를 할당합니다.
* **Executors:** 워커 노드에서 실제 Task를 실행하고 연산 결과를 메모리 및 디스크에 캐싱합니다.

### 2) Narrow vs Wide Dependency
* **Narrow Dependency (`map`, `filter`):** 부모 RDD의 1개 파티션이 자식 RDD의 1개 파티션으로만 매핑됨 (네트워크 Shuffling 없음).
* **Wide Dependency (`groupByKey`, `reduceByKey`, `join`):** 자식 파티션이 여러 부모 파티션의 데이터를 필요로 함 (네트워크를 통한 데이터 재분배, Shuffling 발생).

---

## 3. 💻 실전 예시 코드

### [Spark UI 분석 및 DAG 실행 실습]
```python
from pyspark.sql import SparkSession

spark = SparkSession.builder \
    .appName("SparkArchitectureExploration") \
    .master("local[*]") \
    .getOrCreate()

# 1. Narrow Transformation (Stage 분리 없음)
rdd_raw = spark.sparkContext.parallelize(range(1, 1000000), numSlices=4)
rdd_filtered = rdd_raw.filter(lambda x: x % 2 == 0).map(lambda x: (x % 10, x))

# 2. Wide Transformation (새로운 Stage 생성 및 Shuffling 발생)
rdd_grouped = rdd_filtered.reduceByKey(lambda a, b: a + b)

# 3. Action (실제 DAG 연산 트리거)
results = rdd_grouped.collect()
print("Grouped Aggregation Results:", results)

# http://localhost:4040 에서 Spark UI 확인 가능
```

---

## 4. 🛠️ 실습 과제
1. 로컬 환경에서 Spark UI(`http://localhost:4040`)를 열고, Narrow 연산과 Wide 연산이 포함된 잡을 실행하여 DAG Visualization에서 Stage가 분리되는 지점(Shuffle Read/Write)을 캡처하고 분석하세요.
2. `rdd.toDebugString()` 명령어를 실행하여 Spark의 계통도(Lineage Graph)가 어떻게 생성되는지 확인하세요.

---

## 5. 🎯 기술 면접 & 실무 Q&A
* **Q: Spark에서 RDD의 불변성(Immutability)과 계통도(Lineage)가 장애 복구(Fault Tolerance)에 어떻게 기여하나요?**
  * **A:** RDD는 생성 후 변경되지 않는 불변 객체이며, 어떤 부모 RDD로부터 어떤 연산(Transformation)을 거쳐 생성되었는지를 기록한 계통도(Lineage DAG)를 가집니다. 특정 노드의 장애로 일부 파티션 데이터가 유실되더라도, 전체 데이터를 복제(Replication)해둘 필요 없이 유실된 파티션의 계통도를 따라 해당 연산만 다시 실행하여 빠르게 복구할 수 있습니다.
