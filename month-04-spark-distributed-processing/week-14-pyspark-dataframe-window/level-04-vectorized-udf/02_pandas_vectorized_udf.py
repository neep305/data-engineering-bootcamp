#!/usr/bin/env python3
"""
Week 14 - Level 4 - 실습 02: Apache Arrow 기반 Pandas Vectorized UDF (실제 PySpark)

실제 @pandas_udf 로 벡터화 연산을 수행하고, 동일 로직의 일반 Python UDF와 처리 시간을
벤치마크하여 Arrow Zero-Copy 컬럼 포맷의 성능 이점을 실측합니다.
"""
import time

import pandas as pd
from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.functions import pandas_udf
from pyspark.sql.types import DoubleType


def build_spark(app_name: str) -> SparkSession:
    spark = (
        SparkSession.builder
        .master("local[*]")
        .appName(app_name)
        .config("spark.ui.enabled", "false")
        .config("spark.sql.shuffle.partitions", "8")
        # Pandas UDF는 Apache Arrow 직렬화 사용
        .config("spark.sql.execution.arrow.pyspark.enabled", "true")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")
    return spark


# 일반 Python UDF (비교군)
@F.udf(returnType=DoubleType())
def commission_row_udf(amount, rate):
    return float(amount) * float(rate)


# Pandas Vectorized UDF: pandas.Series 단위로 C레벨 벡터 연산
@pandas_udf(DoubleType())
def commission_pandas_udf(amount: pd.Series, rate: pd.Series) -> pd.Series:
    return amount * rate  # 행 단위 loop 없음, NumPy 벡터 연산


def main():
    print("=" * 75)
    print("🚀 [Vectorized Pandas UDF] Apache Arrow 기반 @pandas_udf 성능 벤치마크")
    print("=" * 75)

    spark = build_spark("week14-l4-pandas-udf")

    df = spark.range(0, 2_000_000).select(
        (F.col("id") % 1000 * 1.0).alias("amount"),
        F.lit(0.15).alias("rate"),
    )

    # 1) 일반 Python UDF
    t0 = time.time()
    std_total = (
        df.withColumn("c", commission_row_udf(F.col("amount"), F.col("rate")))
        .agg(F.sum("c").alias("s")).collect()[0]["s"]
    )
    std_elapsed = time.time() - t0

    # 2) Pandas Vectorized UDF
    t1 = time.time()
    vec_total = (
        df.withColumn("c", commission_pandas_udf(F.col("amount"), F.col("rate")))
        .agg(F.sum("c").alias("s")).collect()[0]["s"]
    )
    vec_elapsed = time.time() - t1

    speedup = std_elapsed / vec_elapsed if vec_elapsed > 0 else float("inf")
    print(f"⏱️ 일반 Python UDF   : {std_elapsed:.2f}s")
    print(f"⚡ Pandas UDF(Arrow) : {vec_elapsed:.2f}s")
    print(f"🚀 속도 향상          : 약 {speedup:.1f}배")

    print("\n✨ 핵심(Apache Arrow):")
    print("  • JVM↔Python이 동일한 Arrow 컬럼 포맷을 공유(Zero-Copy)하여 직렬화 비용 최소화")
    print("  • pandas.Series 단위 NumPy 벡터 연산으로 배치 일괄 처리")

    # 두 방식의 결과가 동일해야 함
    assert abs(std_total - vec_total) < 1e-3, "일반 UDF와 Pandas UDF 결과 불일치"
    expected = df.agg(F.sum(F.col("amount") * F.col("rate")).alias("s")).collect()[0]["s"]
    assert abs(vec_total - expected) < 1e-3, "Pandas UDF 결과가 내장 표현식과 불일치"
    print("\n✅ [Assert] 두 UDF 결과 동일 + 내장 표현식과 일치 검증 완료.")

    print("\n🎉 Level 4 - 02 실습 완료!")


if __name__ == "__main__":
    main()
