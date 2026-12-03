#!/usr/bin/env python3
"""
Week 14 - Level 3 - 실습 02: explode() 배열 평탄화 1:N (실제 PySpark)

실제 explode() 로 주문 내 품목 배열(Array<Struct>)을 1:N 행으로 분해하고,
posexplode() 로 배열 인덱스까지 함께 추출합니다.
"""
from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import (
    StructType, StructField, StringType, ArrayType, IntegerType,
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
    print("🚀 [explode()] 주문 내 품목 배열 1:N 평탄화 (+ posexplode 인덱스)")
    print("=" * 75)

    spark = build_spark("week14-l3-explode")

    item_type = StructType([
        StructField("item_id", StringType()),
        StructField("qty", IntegerType()),
    ])
    schema = StructType([
        StructField("order_id", StringType()),
        StructField("user_id", StringType()),
        StructField("items", ArrayType(item_type)),
    ])

    data = [
        ("ORD-1", "U1", [("IT-A", 2), ("IT-B", 1)]),
        ("ORD-2", "U2", [("IT-C", 5)]),
    ]
    orders = spark.createDataFrame(data, schema=schema)

    # explode: 배열 → 행
    flattened = orders.select(
        "order_id", "user_id",
        F.explode("items").alias("item"),
    ).select(
        "order_id", "user_id",
        F.col("item.item_id").alias("item_id"),
        F.col("item.qty").alias("qty"),
    )
    print("📊 [explode] 평탄화된 단일 품목 레코드:")
    flattened.show(truncate=False)

    # posexplode: 인덱스 + 값
    with_pos = orders.select(
        "order_id",
        F.posexplode("items").alias("item_index", "item"),
    ).select("order_id", "item_index", F.col("item.item_id").alias("item_id"))
    print("📊 [posexplode] 배열 인덱스까지 추출:")
    with_pos.show(truncate=False)

    assert flattened.count() == 3, "총 품목 행 수는 3이어야 함"
    ord1 = with_pos.filter(F.col("order_id") == "ORD-1").orderBy("item_index").collect()
    assert [r["item_index"] for r in ord1] == [0, 1], "posexplode 인덱스가 0,1 이어야 함"
    print("✅ [Assert] explode(3행) & posexplode(인덱스 0,1) 검증 완료.")

    print("\n🎉 Level 3 - 02 실습 완료!")


if __name__ == "__main__":
    main()
