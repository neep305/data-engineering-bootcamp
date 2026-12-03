#!/usr/bin/env python3
"""
Week 15 - Level 1 - 실습 01: 데이터 스큐 실측 감지 (실제 PySpark)

한 키가 전체의 80%를 차지하는 실제 스큐 데이터를 만들고, spark_partition_id()로
파티션별 행 수를 집계해 표준편차/스큐 비율을 계산, Straggler 위험을 진단합니다.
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


def main():
    print("=" * 75)
    print("🚀 [Data Skew Detector] 파티션별 실측 편중 & Straggler 진단")
    print("=" * 75)

    spark = build_spark("week15-l1-skew-detect")

    # 'SUPER_USER'가 전체의 ~80%를 차지하는 스큐 데이터
    base = spark.range(0, 200000)
    skewed = base.withColumn(
        "key",
        F.when(F.col("id") % 100 < 80, F.lit("SUPER_USER")).otherwise(
            F.concat(F.lit("USER_"), (F.col("id") % 100).cast("string"))
        ),
    )

    # 키 기준 재분배 후, 실제 파티션별 행 수를 측정
    repartitioned = skewed.repartition(8, "key")
    part_counts = (
        repartitioned.withColumn("pid", F.spark_partition_id())
        .groupBy("pid")
        .count()
        .orderBy(F.desc("count"))
    )
    print("📦 파티션별 실제 행 수(스큐로 인해 특정 파티션에 쏠림):")
    part_counts.show()

    stats = part_counts.select(
        F.max("count").alias("mx"),
        F.avg("count").alias("avg"),
        F.stddev("count").alias("std"),
    ).collect()[0]
    skew_ratio = stats["mx"] / stats["avg"]
    print(f"📊 최대/평균 = {stats['mx']:,} / {stats['avg']:,.0f} → 스큐 비율 {skew_ratio:.1f}배 "
          f"(표준편차 {stats['std']:,.0f})")

    if skew_ratio >= 3.0:
        print("\n🚨 [CRITICAL SKEW] 심각한 쏠림! 단일 태스크 Straggler & OOM 위험")
        print("  👉 조치: Salting / AQE skewJoin / Broadcast Join")
    else:
        print("\n🟢 [HEALTHY] 균등 분산")

    assert skew_ratio >= 3.0, "이 데이터셋은 심각한 스큐(3배 이상)를 보여야 합니다"
    print("\n✅ [Assert] 실측 파티션 스큐 비율이 3배 이상임을 확인.")

    print("\n🎉 Level 1 - 01 실습 완료!")


if __name__ == "__main__":
    main()
