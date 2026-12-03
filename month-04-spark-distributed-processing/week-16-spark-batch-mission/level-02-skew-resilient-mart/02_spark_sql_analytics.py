#!/usr/bin/env python3
"""
Week 16 - Level 2 - 실습 02: Spark SQL 기반 RFM 세분화 (실제 PySpark)

실제 Spark SQL로 fact_purchases 뷰를 만들고 frequency/monetary/recency + retention_days
(첫/마지막 구매 간격)를 계산하여 RFM 세그먼트를 분류합니다.
"""
from pyspark.sql import SparkSession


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
    print("🚀 [Spark SQL Analytics] 분산 SQL 기반 RFM 세분화 (+ retention_days)")
    print("=" * 75)

    spark = build_spark("week16-l2-sql")

    fact = spark.createDataFrame(
        [
            ("U101", 150.0, "2026-08-01"),
            ("U101", 200.0, "2026-08-31"),
            ("U102", 50.0, "2026-08-15"),
            ("U103", 800.0, "2026-08-29"),
        ],
        schema=["user_id", "amount_usd", "order_date"],
    )
    fact.createOrReplaceTempView("fact_purchases")

    result = spark.sql(
        """
        SELECT
            user_id,
            COUNT(*) AS frequency,
            ROUND(SUM(amount_usd), 2) AS monetary,
            MAX(order_date) AS last_order_date,
            DATEDIFF(MAX(order_date), MIN(order_date)) AS retention_days,
            CASE
                WHEN SUM(amount_usd) >= 500 THEN 'CHAMPION'
                WHEN COUNT(*) >= 2 THEN 'LOYAL_CUSTOMER'
                ELSE 'POTENTIAL'
            END AS rfm_segment
        FROM fact_purchases
        GROUP BY user_id
        ORDER BY monetary DESC
        """
    )

    print("📊 [RFM Analysis Result]:")
    result.show(truncate=False)

    rows = {r["user_id"]: r for r in result.collect()}
    assert rows["U103"]["rfm_segment"] == "CHAMPION", "800달러 U103은 CHAMPION 이어야 함"
    assert rows["U101"]["rfm_segment"] == "LOYAL_CUSTOMER", "2회 구매 U101은 LOYAL 이어야 함"
    assert rows["U101"]["retention_days"] == 30, "U101 유지일수는 30일(08-01~08-31)"
    assert rows["U102"]["rfm_segment"] == "POTENTIAL"
    print("✅ [Assert] RFM 세그먼트 & retention_days(30) 계산 검증 완료.")

    print("\n🎉 Level 2 - 02 실습 완료!")


if __name__ == "__main__":
    main()
