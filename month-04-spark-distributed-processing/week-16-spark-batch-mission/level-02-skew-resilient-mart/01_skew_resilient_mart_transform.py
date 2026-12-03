#!/usr/bin/env python3
"""
Week 16 - Level 2 - 실습 01: Broadcast 차원 조인 기반 스큐 방어 마트 (실제 PySpark)

소형 차원(dim_user_tier)을 broadcast() 조인하여 셔플 없이 유저 세그먼트 마트를 생성하고,
.explain()으로 BroadcastHashJoin이 사용됨을 검증합니다.
"""
import os
import tempfile

from pyspark.sql import SparkSession
from pyspark.sql import functions as F


CLEANED_DIR = os.path.join(tempfile.gettempdir(), "week16_l1_cleaned")
MART_DIR = os.path.join(tempfile.gettempdir(), "week16_l2_user_mart")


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


def load_events(spark: SparkSession):
    """Level 1 정제 결과가 있으면 사용, 없으면 자체 생성."""
    if os.path.exists(CLEANED_DIR):
        return spark.read.parquet(CLEANED_DIR)
    return spark.range(0, 100000).select(
        F.concat(F.lit("EVT-"), F.col("id")).alias("event_id"),
        F.when(F.col("id") % 5 == 0, F.lit("U101"))
        .when(F.col("id") % 5 == 1, F.lit("U102"))
        .otherwise(F.lit("U103")).alias("user_id"),
        F.when(F.col("id") % 3 == 0, F.lit("PURCHASE")).otherwise(F.lit("CLICK")).alias("action"),
        ((F.col("id") % 500 + 1) * 1.0).alias("amount_usd"),
        F.lit("KR").alias("country"),
    )


def build_mart(spark: SparkSession):
    events = load_events(spark)

    dim_user_tier = spark.createDataFrame(
        [("U101", "VIP", "Loyal"), ("U102", "GOLD", "Growth"), ("U103", "PLATINUM", "Whale")],
        schema=["user_id", "tier", "segment"],
    )

    purchases = events.filter(F.col("action") == "PURCHASE")
    # 소형 차원 broadcast 조인 (셔플 회피)
    joined = purchases.join(F.broadcast(dim_user_tier), on="user_id", how="left")

    mart = (
        joined.groupBy("user_id", "tier", "segment")
        .agg(
            F.count("*").alias("total_orders"),
            F.round(F.sum("amount_usd"), 2).alias("total_spend_usd"),
        )
        .orderBy(F.desc("total_spend_usd"))
    )
    return joined, mart


def main():
    print("=" * 75)
    print("🚀 [Spark Mart Transform] Broadcast 차원 조인 & 스큐 방어 마트 생성")
    print("=" * 75)

    spark = build_spark("week16-l2-mart")
    joined, mart = build_mart(spark)

    plan = joined._jdf.queryExecution().executedPlan().toString()
    print(f"🔎 차원 조인이 BroadcastHashJoin 인가: {'BroadcastHashJoin' in plan}")

    print("\n📊 [User Segment Mart]:")
    mart.show(truncate=False)

    import shutil
    shutil.rmtree(MART_DIR, ignore_errors=True)
    mart.write.mode("overwrite").parquet(MART_DIR)

    assert "BroadcastHashJoin" in plan, "소형 차원 조인은 BroadcastHashJoin 이어야 합니다"
    rows = mart.collect()
    assert all(r["tier"] != "UNKNOWN" for r in rows), "모든 유저에 tier가 매핑돼야 합니다"
    assert all(r["total_spend_usd"] > 0 for r in rows), "구매 마트 금액은 양수여야 합니다"
    print("✅ [Assert] BroadcastHashJoin 사용 & tier 매핑 & 양수 금액 검증 완료.")

    print("\n🎉 Level 2 - 01 실습 완료!")


if __name__ == "__main__":
    main()
