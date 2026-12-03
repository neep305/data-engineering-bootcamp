#!/usr/bin/env python3
"""
Week 13 - Level 2 - 실습 02: spark.sql.shuffle.partitions 실측 튜닝 (실제 PySpark)

실제로 spark.sql.shuffle.partitions 값을 바꿔가며 groupBy 셔플 후 결과 파티션 수가
설정값과 일치함을 df.rdd.getNumPartitions()로 확인하고, 데이터 규모별 권장 파티션 수를
계산합니다.
"""
from pyspark.sql import SparkSession
from pyspark.sql import functions as F


def build_spark(app_name: str) -> SparkSession:
    spark = (
        SparkSession.builder
        .master("local[*]")
        .appName(app_name)
        .config("spark.ui.enabled", "false")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")
    return spark


def calculate_optimal_shuffle_partitions(dataset_size_gb: float, target_partition_size_mb: int = 128) -> int:
    dataset_size_mb = dataset_size_gb * 1024
    recommended = max(1, int(dataset_size_mb / target_partition_size_mb))
    print(f"📊 {dataset_size_gb} GB 처리 시 권장 spark.sql.shuffle.partitions = {recommended}")
    print(f"   (각 파티션 약 {target_partition_size_mb}MB 유지 → GC 부하 최소화 & 코어 활용 극대화)")
    return recommended


def measure_shuffle_partitions(spark: SparkSession, n_partitions: int) -> int:
    """설정값을 바꾼 뒤 실제 groupBy 결과의 파티션 수를 반환."""
    # AQE는 셔플 파티션을 런타임에 합치므로, 순수 설정 효과 관찰을 위해 비활성화
    spark.conf.set("spark.sql.adaptive.enabled", "false")
    spark.conf.set("spark.sql.shuffle.partitions", str(n_partitions))

    df = spark.range(0, 100000).withColumn("key", F.col("id") % 500)
    grouped = df.groupBy("key").agg(F.count("*").alias("cnt"))
    actual = grouped.rdd.getNumPartitions()
    print(f"  • 설정 spark.sql.shuffle.partitions={n_partitions:<4} → 실제 결과 파티션 수 = {actual}")
    assert actual == n_partitions, f"셔플 파티션 수 불일치: {actual} != {n_partitions}"
    return actual


def main():
    print("=" * 75)
    print("🚀 [Shuffle Partition Tuning] 실제 셔플 파티션 수 실측 & 규모별 계산")
    print("=" * 75)

    spark = build_spark("week13-l2-shuffle-tuning")

    print("🔬 [실측] 설정값에 따라 셔플 후 파티션 수가 실제로 바뀌는지 검증:")
    measure_shuffle_partitions(spark, 8)
    measure_shuffle_partitions(spark, 16)
    measure_shuffle_partitions(spark, 64)

    print("\n📌 기본값 200의 함정:")
    print("  ⚠️ 소용량(1GB 미만)에서 200개 → 수많은 빈 태스크 오버헤드로 느려짐")
    print("  🚨 대용량(100GB↑)에서 200개 → 파티션당 500MB+ 로 OOM 위험\n")

    print("--- [시나리오 1: 소용량 개발 환경 (100MB)] ---")
    calculate_optimal_shuffle_partitions(0.1)
    print("\n--- [시나리오 2: 프로덕션 대용량 배치 (500GB)] ---")
    p500 = calculate_optimal_shuffle_partitions(500.0)
    assert p500 == 4000, f"500GB 권장 파티션 계산 오류: {p500}"

    print("\n✅ [Assert] 설정값=실제 파티션 수 일치, 규모별 계산까지 검증 완료.")
    print("\n🎉 Level 2 - 02 실습 완료!")


if __name__ == "__main__":
    main()
