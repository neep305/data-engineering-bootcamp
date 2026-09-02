# 📂 Week 15: Spark 튜닝 & 성능 최적화 (Data Skew & File Formats)

---

## 1. 🎯 학습 목표
* 빅데이터 파일 포맷(Parquet, ORC)의 Columnar 압축(Snappy) 및 Row Group 인덱싱 원리를 이해합니다.
* Spark 성능 저하의 주범인 데이터 편향(Data Skew)과 Shuffling Spill 현상을 진단합니다.
* Broadcast Hash Join(BHJ)과 Salting(키 분산 솔팅) 기법을 통해 Skew 문제를 완벽하게 해결합니다.

---

## 2. 📖 핵심 개념 요약

### 1) Data Skew (데이터 편향 현상)
* 특정 파티션 키(예: 특정 인기 인플루언서 ID, Null 값 등)에 비정상적으로 대량의 데이터가 몰려, 199개 태스크는 1초 만에 끝나는데 1개 태스크가 몇 시간 동안 끝나지 않거나 OOM(Spill to Disk)으로 뻗는 현상입니다.

### 2) Solutions (해결책)
* **Broadcast Join:** 작은 테이블(일반적으로 10MB~수백MB 이하)을 모든 Executor 메모리에 복제하여 Shuffling 자체를 제거.
* **Salting:** Skew가 심한 대용량 키에 임의의 난수(Salt 0~N)를 덧붙여 여러 파티션으로 강제 분산 조인.

---

## 3. 💻 실전 예시 코드

### [Salting 기법을 활용한 Skewed Join 최적화]
```python
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, concat, lit, rand, floor, explode, array, broadcast

spark = SparkSession.builder.appName("SparkSkewOptimization").getOrCreate()

large_fact_df = spark.read.parquet("s3a://data-lake/raw/heavy_skewed_events/")
dim_user_df = spark.read.parquet("s3a://data-lake/raw/dim_users/")

# --- 방법 1: 차원 테이블이 충분히 작은 경우 Broadcast Join ---
# Shuffling을 완전히 방지
fast_join_df = large_fact_df.join(broadcast(dim_user_df), "user_id")

# --- 방법 2: 양쪽 모두 대용량이어서 Skew가 발생할 때 Salting 기법 적용 ---
SALT_FACTOR = 10  # 10개로 분산

# Fact 테이블의 편향된 user_id에 0~9 랜덤 Salt 추가
fact_salted = large_fact_df.withColumn("salt", floor(rand() * SALT_FACTOR)) \
                           .withColumn("salted_user_id", concat(col("user_id"), lit("_"), col("salt")))

# Dimension 테이블은 0~9까지 Salt를 복제(Explode)하여 10배로 확장
dim_salted = dim_user_df.withColumn("salt_array", array([lit(i) for i in range(SALT_FACTOR)])) \
                        .withColumn("salt", explode("salt_array")) \
                        .withColumn("salted_user_id", concat(col("user_id"), lit("_"), col("salt")))

# Shuffling 병목 없이 모든 Executor에 균등하게 분산 조인 수행
balanced_join_df = fact_salted.join(dim_salted, "salted_user_id").drop("salt", "salted_user_id")

balanced_join_df.write.mode("overwrite").parquet("s3a://data-lake/marts/optimized_events/")
```

---

## 4. 🛠️ 실습 과제
1. Null 값이나 특정 단일 ID가 80%를 차지하는 인위적인 Skew 데이터셋(1천만 건)을 생성하고, 일반 Join과 Salting Join 실행 시 Spark UI의 Task Timeline 및 Spill(Memory/Disk) 지표를 비교 분석하세요.
2. `coalesce`와 `repartition`의 차이를 이해하고 출력 파일 개수 및 파티션 당 최적 용량(128MB~256MB)을 맞추는 스크립트를 작성하세요.

---

## 5. 🎯 기술 면접 & 실무 Q&A
* **Q: Spark에서 `repartition()`과 `coalesce()`의 차이점과 적절한 사용 시점은?**
  * **A:** `repartition()`은 파티션 수를 늘리거나 줄일 수 있으며 항상 전체 Shuffling을 발생시켜 데이터를 균등하게 재분배합니다. 반면 `coalesce()`는 기존 파티션들을 단순히 병합하여 파티션 수를 **줄일 때만** 사용되며, Shuffling을 발생시키지 않아 성능이 훨씬 뛰어납니다. 따라서 필터링 후 줄어든 데이터를 저장하기 직전에는 `coalesce()`를 사용하는 것이 유리합니다.
