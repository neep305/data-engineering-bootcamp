#!/usr/bin/env python3
"""
Week 14 - Level 3 - 실습 01: 중첩 Struct & Array 타입 다루기 (실제 PySpark)

실제 중첩 StructType/ArrayType 스키마로 JSON을 파싱하고, 점(.) 표기 중첩 접근과
array_contains() 로 배열 포함 여부를 검사합니다.
"""
from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import (
    StructType, StructField, StringType, ArrayType,
)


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


def main():
    print("=" * 75)
    print("🚀 [Complex Types] 중첩 Struct 점(.)표기 접근 & array_contains")
    print("=" * 75)

    spark = build_spark("week14-l3-nested")

    schema = StructType([
        StructField("user_id", StringType(), False),
        StructField("user_profile", StructType([
            StructField("name", StringType()),
            StructField("device", StructType([
                StructField("os", StringType()),
                StructField("version", StringType()),
            ])),
        ])),
        StructField("tags", ArrayType(StringType())),
    ])

    data = [
        ("U-1001", ("Jason", ("iOS", "17.4")), ["premium", "early_adopter", "tech"]),
        ("U-1002", ("Mina", ("Android", "14")), ["basic"]),
    ]
    df = spark.createDataFrame(data, schema=schema)

    print("📄 중첩 스키마:")
    df.printSchema()

    enriched = df.select(
        "user_id",
        F.col("user_profile.name").alias("name"),
        F.col("user_profile.device.os").alias("device_os"),
        F.array_contains(F.col("tags"), "premium").alias("is_premium"),
        F.size(F.col("tags")).alias("tag_count"),
    )
    print("📊 중첩 구조체 평탄 접근 결과:")
    enriched.show(truncate=False)

    rows = {r["user_id"]: r for r in enriched.collect()}
    assert rows["U-1001"]["device_os"] == "iOS"
    assert rows["U-1001"]["is_premium"] is True
    assert rows["U-1002"]["is_premium"] is False
    assert rows["U-1001"]["tag_count"] == 3
    print("✅ [Assert] 중첩 접근(device.os) & array_contains(premium) 검증 완료.")

    print("\n🎉 Level 3 - 01 실습 완료!")


if __name__ == "__main__":
    main()
