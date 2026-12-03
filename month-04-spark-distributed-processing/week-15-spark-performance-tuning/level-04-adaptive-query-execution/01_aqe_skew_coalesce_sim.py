#!/usr/bin/env python3
"""
Week 15 - Level 4 - 실습 01: AQE 동적 셔플 파티션 병합 실측 (실제 PySpark)

동일 groupBy 잡을 AQE OFF/ON 으로 각각 실행하여, AQE가 런타임에 과다한 셔플 파티션
(200개)을 실제 데이터 크기에 맞게 자동 병합(coalesce)하는 것을 실측 검증합니다.
"""
from pyspark.sql import SparkSession
from pyspark.sql import functions as F


def build_spark(app_name: str) -> SparkSession:
    spark = (
        SparkSession.builder
        .master("local[*]")
        .appName(app_name)
        .config("spark.ui.enabled", "false")
        .config("spark.sql.shuffle.partitions", "200")
        .config("spark.sql.adaptive.coalescePartitions.enabled", "true")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")
    return spark


def count_result_partitions(spark: SparkSession, aqe: bool) -> int:
    spark.conf.set("spark.sql.adaptive.enabled", "true" if aqe else "false")
    df = spark.range(0, 100000).withColumn("k", F.col("id") % 20)
    g = df.groupBy("k").agg(F.count("*").alias("c"))
    g.collect()  # AQE는 런타임 최적화라 액션 후 최종 파티션 수가 확정됨
    return g.rdd.getNumPartitions()


def main():
    print("=" * 75)
    print("🚀 [AQE] 런타임 셔플 파티션 자동 병합(coalesce) 실측 (OFF vs ON)")
    print("=" * 75)

    spark = build_spark("week15-l4-aqe")

    off = count_result_partitions(spark, aqe=False)
    on = count_result_partitions(spark, aqe=True)

    print(f"🔴 AQE OFF: shuffle.partitions=200 그대로 → 결과 파티션 {off}개 (대부분 빈 파티션 = 오버헤드)")
    print(f"🟢 AQE ON : 실제 데이터 크기 기준 런타임 병합 → 결과 파티션 {on}개")

    print("\n✨ AQE 3대 런타임 최적화:")
    print("  1) Coalesce Shuffle Partitions : 과다 셔플 파티션 자동 병합 (이번 실습에서 실측)")
    print("  2) Convert SMJ → BHJ           : 런타임에 작아진 테이블을 브로드캐스트 조인으로 전환")
    print("  3) Optimize Skew Join          : 비대해진 스큐 파티션을 런타임에 잘게 분할")

    assert off == 200, f"AQE OFF에서는 200 파티션이 유지되어야 함 (got {off})"
    assert on < off, f"AQE ON은 파티션을 병합해 줄여야 함 (off={off}, on={on})"
    print("\n✅ [Assert] AQE ON이 셔플 파티션을 런타임에 병합(200→소수)함을 실측 확인.")

    print("\n🎉 Level 4 - 01 실습 완료!")


if __name__ == "__main__":
    main()
