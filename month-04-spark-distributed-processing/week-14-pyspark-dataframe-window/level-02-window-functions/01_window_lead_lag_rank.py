#!/usr/bin/env python3
"""
Week 14 - Level 2 - 실습 01: Window 함수 rank / row_number / lag / lead (실제 PySpark)

실제 Window.partitionBy("category").orderBy(...) 스펙으로 카테고리별 매출 순위와
전일 대비 증감(lag)을 계산합니다.
"""
from pyspark.sql import SparkSession, Window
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


def main():
    print("=" * 75)
    print("🚀 [PySpark Window] 카테고리별 매출 순위(rank) & 전일 대비 증감(lag)")
    print("=" * 75)

    spark = build_spark("week14-l2-rank")

    sales = spark.createDataFrame(
        [
            ("Electronics", "Laptop", "2026-08-01", 1200000),
            ("Electronics", "Smartphone", "2026-08-02", 900000),
            ("Electronics", "Tablet", "2026-08-03", 600000),
            ("Fashion", "Jacket", "2026-08-01", 150000),
            ("Fashion", "Shoes", "2026-08-02", 120000),
            ("Fashion", "Hat", "2026-08-03", 50000),
        ],
        schema=["category", "product_name", "sale_date", "revenue"],
    )

    rank_win = Window.partitionBy("category").orderBy(F.col("revenue").desc())
    time_win = Window.partitionBy("category").orderBy(F.col("sale_date").asc())

    result = (
        sales
        .withColumn("row_num", F.row_number().over(rank_win))
        .withColumn("rank", F.rank().over(rank_win))
        .withColumn("dense_rank", F.dense_rank().over(rank_win))
        .withColumn("prev_day_revenue", F.lag("revenue", 1).over(time_win))
        .withColumn("next_day_revenue", F.lead("revenue", 1).over(time_win))
        .orderBy("category", "row_num")
    )

    print("📊 [Window Query Result]:")
    result.show(truncate=False)

    rows = {(r["category"], r["product_name"]): r for r in result.collect()}
    # Electronics 최고 매출 Laptop은 rank 1, 전일 값 없음(NULL)
    assert rows[("Electronics", "Laptop")]["rank"] == 1
    assert rows[("Electronics", "Laptop")]["prev_day_revenue"] is None
    # 시간순 lag: Smartphone(08-02)의 전일 = Laptop(08-01) 1,200,000
    assert rows[("Electronics", "Smartphone")]["prev_day_revenue"] == 1200000
    print("✅ [Assert] rank / lag(전일 매출) 계산 결과 검증 완료.")

    print("\n🎉 Level 2 - 01 실습 완료!")


if __name__ == "__main__":
    main()
