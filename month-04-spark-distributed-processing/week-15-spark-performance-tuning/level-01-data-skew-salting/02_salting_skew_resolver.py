#!/usr/bin/env python3
"""
Week 15 - Level 1 - 실습 02: Salting(소금치기) 2단계 분산 집계 (실제 PySpark)

쏠림 키에 임의 salt(0~salt_factor-1)를 붙여 1차 부분 집계로 파티션을 균등 분산한 뒤,
salt를 제거하고 2차로 최종 병합합니다. 결과가 naive groupBy와 동일함을 검증합니다.
"""
from pyspark.sql import SparkSession
from pyspark.sql import functions as F


def build_spark(app_name: str) -> SparkSession:
    spark = (
        SparkSession.builder
        .master("local[*]")
        .appName(app_name)
        .config("spark.ui.enabled", "false")
        .config("spark.sql.adaptive.enabled", "false")
        .config("spark.sql.shuffle.partitions", "8")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")
    return spark


def salted_count(df, salt_factor: int):
    """Salting 2단계 집계: (1) (key, salt) 부분집계로 쏠림 분산 (2) key로 최종 병합.

    key 값 자체에 '_'가 포함될 수 있으므로 문자열 분해 대신 salt를 별도 컬럼으로
    유지하여 (key, salt) 복합키로 셔플을 분산한다.
    """
    salted = df.withColumn("salt", (F.rand(seed=42) * salt_factor).cast("int"))
    salted = salted.withColumn(
        "salted_key", F.concat_ws("#", F.col("key"), F.col("salt"))
    )

    # 1차: (key, salt) 복합키 기준 부분 집계 → SUPER_USER가 salt개로 분산됨
    stage1 = salted.groupBy("key", "salt", "salted_key").agg(
        F.count("*").alias("partial_cnt")
    )
    # 2차: 원본 key로만 최종 병합 (salt 제거)
    stage2 = stage1.groupBy("key").agg(F.sum("partial_cnt").alias("cnt"))
    return stage1, stage2


def main():
    print("=" * 75)
    print("🧂 [Salting] 쏠림 키를 salt로 분산 → 2단계 집계로 OOM 없이 처리")
    print("=" * 75)

    spark = build_spark("week15-l1-salting")
    salt_factor = 5

    df = spark.range(0, 100500).withColumn(
        "key",
        F.when(F.col("id") < 100000, F.lit("SUPER_USER")).otherwise(F.lit("USER_B")),
    ).select("key")

    # 기준값(naive groupBy)
    naive = {r["key"]: r["cnt"] for r in
             df.groupBy("key").agg(F.count("*").alias("cnt")).collect()}
    print(f"📊 기준(naive groupBy): {naive}")

    stage1, stage2 = salted_count(df, salt_factor)
    print(f"\n1️⃣ [Stage 1] 'SUPER_USER'가 salt로 {salt_factor}개 가상 키로 분산된 부분 집계:")
    stage1.filter(F.col("salted_key").startswith("SUPER_USER")).orderBy("salted_key").show()

    salted_result = {r["key"]: r["cnt"] for r in stage2.collect()}
    print(f"2️⃣ [Stage 2] salt 제거 후 최종 병합 집계: {salted_result}")

    # 분산 효과: SUPER_USER가 salt_factor개 부분키로 쪼개졌는지
    n_super_buckets = stage1.filter(F.col("salted_key").startswith("SUPER_USER")).count()
    assert n_super_buckets == salt_factor, f"salt 분산 실패: {n_super_buckets} != {salt_factor}"
    # 정확성: salting 결과가 naive와 완전히 동일
    assert salted_result == naive, f"Salting 집계가 기준과 불일치: {salted_result} != {naive}"
    print(f"\n✅ [Assert] SUPER_USER가 {salt_factor}개로 분산 + 최종 집계가 naive와 정확히 일치.")

    print("\n🎉 Level 1 - 02 실습 완료!")


if __name__ == "__main__":
    main()
