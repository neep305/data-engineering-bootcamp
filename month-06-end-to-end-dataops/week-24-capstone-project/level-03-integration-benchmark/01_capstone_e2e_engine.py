#!/usr/bin/env python3
"""
Week 24 - Level 3 - 실습 01: Capstone E2E Pipeline Engine (실제 PySpark)

Bronze ➔ Silver ➔ Gold 메달리온 파이프라인을 단일 SparkSession(local[*]) 위에서
하나의 원자적 실행으로 wiring 하는 통합 엔진입니다. 모든 단계가 실제 Spark
DataFrame 변환/집계로 동작합니다.
"""
import time

from pyspark.sql import SparkSession, DataFrame
from pyspark.sql import functions as F
from pyspark.sql.types import (
    StructType, StructField, StringType, IntegerType,
)


BRONZE_SCHEMA = StructType([
    StructField("event_id", StringType(), True),
    StructField("user_id", StringType(), True),
    StructField("event_type", StringType(), True),
    StructField("amount", IntegerType(), True),
    StructField("event_time", StringType(), True),
])


class CapstoneSparkEngine:
    """Bronze ➔ Silver ➔ Gold 를 실제 Spark 로 실행하는 통합 엔진."""

    def __init__(self, spark: SparkSession = None, analysis_date: str = "2026-09-01"):
        self.spark = spark or self._build_spark()
        self.analysis_date = analysis_date
        self._owns_spark = spark is None

    @staticmethod
    def _build_spark() -> SparkSession:
        spark = (
            SparkSession.builder
            .master("local[*]")
            .appName("capstone-e2e-engine")
            .config("spark.sql.shuffle.partitions", "8")
            .config("spark.ui.showConsoleProgress", "false")
            .getOrCreate()
        )
        spark.sparkContext.setLogLevel("WARN")
        return spark

    def ingest_bronze(self, raw_events: list) -> DataFrame:
        """🥉 원천 이벤트(dict 리스트)를 Bronze DataFrame 으로 수집."""
        return self.spark.createDataFrame(raw_events, schema=BRONZE_SCHEMA)

    def curate_silver(self, bronze_df: DataFrame) -> DataFrame:
        """🥈 타입 캐스팅 + 불량 격리 + event_id 중복 제거."""
        return (
            bronze_df
            .withColumn("event_type", F.upper(F.col("event_type")))
            .withColumn("event_date", F.to_date(F.col("event_time").substr(1, 10)))
            .filter(
                (F.col("user_id").isNotNull())
                & (F.col("amount").isNotNull())
                & (F.col("amount") > 0)
                & (F.col("event_date").isNotNull())
            )
            .dropDuplicates(["event_id"])
            .selectExpr(
                "event_id", "user_id", "event_type",
                "amount AS amount_krw", "event_date",
            )
        )

    def aggregate_gold(self, silver_df: DataFrame) -> DataFrame:
        """🥇 고객별 RFM 마트 집계."""
        payments = silver_df.filter(F.col("event_type") == "PAYMENT")
        return (
            payments.groupBy("user_id")
            .agg(
                F.count("*").alias("frequency"),
                F.sum("amount_krw").alias("monetary"),
                F.max("event_date").alias("last_purchase_date"),
            )
            .withColumn(
                "recency_days",
                F.datediff(F.lit(self.analysis_date).cast("date"), F.col("last_purchase_date")),
            )
            .withColumn(
                "customer_tier",
                F.when(F.col("monetary") >= 100000, "VIP")
                 .when(F.col("frequency") >= 2, "LOYAL")
                 .otherwise("STANDARD"),
            )
            .select("user_id", "recency_days", "frequency", "monetary",
                    "last_purchase_date", "customer_tier")
        )

    def run_full_pipeline(self, raw_events: list) -> dict:
        """Bronze ➔ Silver ➔ Gold 를 한 번의 실행으로 wiring."""
        t0 = time.perf_counter()

        bronze_df = self.ingest_bronze(raw_events)
        bronze_cnt = bronze_df.count()

        silver_df = self.curate_silver(bronze_df).cache()
        silver_cnt = silver_df.count()

        gold_df = self.aggregate_gold(silver_df)
        gold_cnt = gold_df.count()   # action → 전체 파이프라인 실제 구동

        latency_ms = (time.perf_counter() - t0) * 1000
        result = {
            "status": "SUCCESS",
            "bronze_rows": bronze_cnt,
            "silver_rows": silver_cnt,
            "gold_mart_rows": gold_cnt,
            "latency_ms": latency_ms,
        }
        self._last_gold_df = gold_df
        return result

    def stop(self):
        if self._owns_spark:
            self.spark.stop()


def main():
    print("=" * 75)
    print("🚀 [Capstone Engine] Bronze ➔ Silver ➔ Gold E2E 통합 파이프라인 (Real Spark)")
    print("=" * 75)

    engine = CapstoneSparkEngine()
    try:
        data = [
            {"event_id": "E1", "user_id": "U100", "event_type": "PAYMENT", "amount": 50000, "event_time": "2026-08-30T10:00:00"},
            {"event_id": "E2", "user_id": "U100", "event_type": "PAYMENT", "amount": 75000, "event_time": "2026-08-31T09:00:00"},
            {"event_id": "E3", "user_id": "U200", "event_type": "PAYMENT", "amount": 120000, "event_time": "2026-08-29T14:00:00"},
            {"event_id": "E3", "user_id": "U200", "event_type": "PAYMENT", "amount": 120000, "event_time": "2026-08-29T14:00:00"},  # 중복
            {"event_id": "E4", "user_id": None, "event_type": "PAYMENT", "amount": 9999, "event_time": "2026-08-29T14:00:00"},      # 불량
        ]
        res = engine.run_full_pipeline(data)
        print(f"✅ 실행 결과: {res}")
        print("\n📊 [Gold RFM Mart]")
        engine._last_gold_df.show(truncate=False)
    finally:
        engine.stop()

    print("\n🎉 Level 3 - 01 실습 완료!")


if __name__ == "__main__":
    main()
