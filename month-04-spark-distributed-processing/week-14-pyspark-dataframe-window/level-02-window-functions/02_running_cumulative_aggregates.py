#!/usr/bin/env python3
"""
Week 14 - Level 2 - 실습 02: rowsBetween 누적합 & 이동평균 (실제 PySpark)

실제 Window.orderBy(...).rowsBetween(...) 프레임으로 일자별 누적 매출(Running Total)과
3일 이동평균(Moving Average)을 계산합니다.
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
    print("🚀 [Window Aggregate] rowsBetween 누적 매출(Running Total) & 3일 이동평균")
    print("=" * 75)

    spark = build_spark("week14-l2-running")

    daily = spark.createDataFrame(
        [
            ("2026-08-01", 100000),
            ("2026-08-02", 150000),
            ("2026-08-03", 200000),
            ("2026-08-04", 120000),
            ("2026-08-05", 300000),
        ],
        schema=["sale_date", "daily_amount"],
    )

    running_win = Window.orderBy("sale_date").rowsBetween(
        Window.unboundedPreceding, Window.currentRow
    )
    moving_win = Window.orderBy("sale_date").rowsBetween(-2, Window.currentRow)

    result = (
        daily
        .withColumn("running_total", F.sum("daily_amount").over(running_win))
        .withColumn("moving_avg_3d", F.avg("daily_amount").over(moving_win))
        .orderBy("sale_date")
    )

    print("📊 [Running Total & 3일 이동평균]:")
    result.show(truncate=False)

    rows = {r["sale_date"]: r for r in result.collect()}
    # 누적합 검증
    assert rows["2026-08-01"]["running_total"] == 100000
    assert rows["2026-08-03"]["running_total"] == 450000
    assert rows["2026-08-05"]["running_total"] == 870000
    # 3일 이동평균: 08-03 = (100000+150000+200000)/3 = 150000
    assert abs(rows["2026-08-03"]["moving_avg_3d"] - 150000.0) < 1e-6
    print("✅ [Assert] 누적합(870,000) & 3일 이동평균 계산 검증 완료.")

    print("\n🎉 Level 2 - 02 실습 완료!")


if __name__ == "__main__":
    main()
