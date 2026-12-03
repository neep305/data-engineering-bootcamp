#!/usr/bin/env python3
"""
Week 14 - Level 4 - 실습 01: 일반 Python UDF의 Row-by-Row 직렬화 병목 (실제 PySpark)

실제 @udf 로 사용자 정의 함수를 등록/실행하여 결과를 검증하고, 이 방식이 매 행마다
JVM↔Python 직렬화(Pickle) IPC를 유발해 Catalyst 최적화가 중단되는 이유를 확인합니다.
"""
import time

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import DoubleType


def build_spark(app_name: str) -> SparkSession:
    spark = (
        SparkSession.builder
        .master("local[*]")
        .appName(app_name)
        .config("spark.ui.enabled", "false")
        .config("spark.sql.shuffle.partitions", "8")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")
    return spark


# 일반 Python UDF: 한 행씩 JVM → Python 프로세스로 직렬화되어 호출됨
@F.udf(returnType=DoubleType())
def commission_row_udf(amount, rate):
    return float(amount) * float(rate)


def main():
    print("=" * 75)
    print("🚀 [Standard UDF] Row-by-Row Python UDF의 직렬화 IPC 병목 실측")
    print("=" * 75)

    spark = build_spark("week14-l4-standard-udf")

    df = spark.range(0, 1_000_000).select(
        (F.col("id") % 1000 * 1.0).alias("amount"),
        F.lit(0.15).alias("rate"),
    )

    start = time.time()
    result = df.withColumn("commission", commission_row_udf(F.col("amount"), F.col("rate")))
    total = result.agg(F.sum("commission").alias("s")).collect()[0]["s"]
    elapsed = time.time() - start

    print(f"⏱️ 일반 Python UDF 처리 시간: {elapsed:.2f}s (100만 행)")
    print(f"🧮 커미션 합계: {total:,.2f}")

    print("\n🚨 병목 원인:")
    print("  1. 매 Row마다 JVM → Python 워커로 Pickle 직렬화 후 소켓 IPC 왕복")
    print("  2. Catalyst/WholeStageCodegen이 UDF를 블랙박스로 취급 → 최적화 중단")
    print("  3. 대용량일수록 내장 함수/Pandas UDF 대비 수배~수십배 느려짐")

    # 결과 정확성 검증 (내장 표현식과 동일해야 함)
    expected = df.agg(F.sum(F.col("amount") * F.col("rate")).alias("s")).collect()[0]["s"]
    assert abs(total - expected) < 1e-3, "UDF 결과가 내장 표현식과 불일치"
    print("\n✅ [Assert] UDF 연산 결과가 내장 표현식 결과와 일치함을 확인.")

    print("\n🎉 Level 4 - 01 실습 완료!")


if __name__ == "__main__":
    main()
