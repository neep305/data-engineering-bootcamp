#!/usr/bin/env python3
"""
Week 16 - Level 3 - 실습 01: 분산 데이터 품질 검증 스위트 (실제 PySpark)

실제 Spark 집계로 Completeness(결측), Non-negative(음수), Uniqueness(중복) 제약을
분산 검증하고, 위반 시 assert로 배치를 실패시킵니다.
"""
from pyspark.sql import SparkSession
from pyspark.sql import functions as F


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


def run_distributed_quality_suite(df) -> dict:
    total = df.count()
    null_user = df.filter(F.col("user_id").isNull() | (F.col("user_id") == "")).count()
    negative = df.filter(F.col("amount_usd") < 0).count()
    distinct_ids = df.select("order_id").distinct().count()
    duplicates = total - distinct_ids

    print(f"📊 총 검증 대상: {total:,} 행")
    # 1) Completeness
    assert null_user == 0, f"[FAIL] user_id 결측 {null_user}건"
    print("  ✅ [PASS] Completeness: user_id 결측 0건")
    # 2) Non-negative
    assert negative == 0, f"[FAIL] 음수 금액 {negative}건"
    print("  ✅ [PASS] NonNegative: amount_usd 음수 0건")
    # 3) Uniqueness
    assert duplicates == 0, f"[FAIL] order_id 중복 {duplicates}건"
    print("  ✅ [PASS] Uniqueness: order_id 중복 0건")

    print("🎉 분산 데이터 품질 검증 전체 통과!")
    return {"total": total, "null_user": null_user, "negative": negative, "duplicates": duplicates}


def main():
    print("=" * 75)
    print("🛡️ [Distributed Data Quality] Completeness · NonNegative · Uniqueness")
    print("=" * 75)

    spark = build_spark("week16-l3-quality")

    # 결측/음수/중복이 없는 정상 데이터
    df = spark.range(0, 50000).select(
        F.concat(F.lit("ORD-"), F.col("id")).alias("order_id"),
        F.concat(F.lit("U"), (F.col("id") % 1000).cast("string")).alias("user_id"),
        ((F.col("id") % 900 + 1) * 1.0).alias("amount_usd"),
    )

    report = run_distributed_quality_suite(df)
    assert report["total"] == 50000
    print("\n✅ [Assert] 3대 제약(결측/음수/중복) 모두 위반 0건 검증 완료.")

    print("\n🎉 Level 3 - 01 실습 완료!")


if __name__ == "__main__":
    main()
