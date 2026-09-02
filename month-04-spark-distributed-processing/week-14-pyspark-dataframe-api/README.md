# 📂 Week 14: PySpark Core & DataFrame API

---

## 1. 🎯 학습 목표
* `SparkSession` 구성 및 Catalyst Optimizer의 쿼리 최적화 파이프라인(Logical Plan → Physical Plan → Code Generation)을 이해합니다.
* PySpark DataFrame API를 활용한 대규모 필터링, 조인, 윈도우 집계 연산을 구현합니다.
* Python Custom UDF의 성능상 한계를 파악하고 PySpark 내장 함수(`pyspark.sql.functions`) 및 Pandas Vectorized UDF를 활용합니다.

---

## 2. 📖 핵심 개념 요약

### 1) Catalyst Optimizer
* 관계형 쿼리 플랜을 최적화하는 Spark의 핵심 엔진입니다. 불필요한 컬럼을 제외하는 **Column Pruning**, 조건절을 소스 스캔 단계로 내리는 **Predicate Pushdown** 등을 자동 수행합니다.

### 2) Python UDF vs Native Functions
* Python `@udf`는 JVM과 Python 인터프리터 간의 IPC 직렬화/역직렬화 오버헤드가 막대합니다. 반드시 Catalyst의 최적화를 받는 Spark 내장 함수나 PyArrow 기반 Pandas UDF를 사용해야 합니다.

---

## 3. 💻 실전 예시 코드

### [PySpark 윈도우 분석 및 Pandas UDF]
```python
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, row_number, avg, pandas_udf
from pyspark.sql.window import Window
import pandas as pd

spark = SparkSession.builder \
    .appName("PySparkDataFrameMastery") \
    .config("spark.sql.shuffle.partitions", "200") \
    .getOrCreate()

# 대용량 트랜잭션 데이터 로드
df = spark.read.parquet("s3a://data-lake/transactions/")

# 1. 고성능 Spark 내장 Window 함수 연산
user_window = Window.partitionBy("user_id").orderBy(col("transaction_time").desc())
rolling_window = Window.partitionBy("user_id").orderBy("transaction_time").rowsBetween(-3, 0)

processed_df = df.withColumn("rn", row_number().over(user_window)) \
                 .withColumn("rolling_avg_amount", avg("amount").over(rolling_window)) \
                 .filter(col("rn") <= 5)

# 2. 고성능 Vectorized Pandas UDF 예시 (PyArrow 기반 배치 연산)
@pandas_udf("double")
def calculate_discount_vectorized(amounts: pd.Series, rates: pd.Series) -> pd.Series:
    return amounts * (1.0 - rates)

result_df = processed_df.withColumn("discounted_amount", calculate_discount_vectorized(col("amount"), col("discount_rate")))

result_df.write.mode("overwrite").parquet("s3a://data-lake/marts/user_tx_summary/")
```

---

## 4. 🛠️ 실습 과제
1. 수천만 건의 샘플 거래 데이터셋에 대해 Python 일반 `@udf`와 Spark 내장 함수(`f.when`, `f.concat`), 그리고 `@pandas_udf`의 실행 시간을 벤치마킹하고 비교 보고서를 작성하세요.
2. `explain(extended=True)`를 실행하여 Parsed Logical Plan, Analyzed Logical Plan, Optimized Logical Plan, Physical Plan을 각각 비교 분석하세요.

---

## 5. 🎯 기술 면접 & 실무 Q&A
* **Q: Spark의 Catalyst Optimizer에서 Predicate Pushdown이란 무엇인가요?**
  * **A:** `WHERE` 조건절의 필터링 연산을 전체 데이터를 메모리에 다 읽어들인 후에 수행하지 않고, Parquet 파일 등의 소스 스토리지를 스캔하는 최초 단계에서 바로 적용하여 불필요한 데이터 블록(Row Group)의 I/O를 원천적으로 차단하는 최적화 기법입니다.
