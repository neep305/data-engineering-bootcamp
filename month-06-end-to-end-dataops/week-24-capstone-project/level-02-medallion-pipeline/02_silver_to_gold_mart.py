#!/usr/bin/env python3
"""
Week 24 - Level 2 - 실습 02: Silver ➔ Gold 레이어 비즈니스 마트 집계 (RFM Mart)

[실무 아키텍처] 실제 Apache Spark(PySpark 3.5.1, local[*]) 집계 잡으로 Silver 정제
테이블을 임원 보고용 Gold RFM 고객 세그먼트 마트로 변환하고, `df.write` 로 실제
컬럼너 파일(Parquet)로 적재합니다.

RFM = Recency(최근성) / Frequency(구매빈도) / Monetary(구매금액)
 - Recency   : 분석 기준일 대비 마지막 구매 이후 경과 일수
 - Frequency : 결제 건수(order_count)
 - Monetary  : 총 결제 금액(total_spend)

※ 스트레치 과제) 로컬에서는 Parquet 로 적재하지만, 실무에서는 동일한 df.write 코드에
   .format("delta") 또는 Apache Iceberg 카탈로그를 붙여 ACID 트랜잭션/타임트래블을
   제공하는 레이크하우스 테이블로 승격할 수 있습니다.
"""
import os
import tempfile

from pyspark.sql import SparkSession, DataFrame
from pyspark.sql import functions as F


def create_spark_session(app_name: str = "capstone-silver-to-gold") -> SparkSession:
    """로컬 모드(local[*]) 실제 SparkSession 생성."""
    spark = (
        SparkSession.builder
        .master("local[*]")
        .appName(app_name)
        .config("spark.sql.shuffle.partitions", "4")
        .config("spark.ui.showConsoleProgress", "false")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("WARN")
    return spark


def build_gold_rfm_mart(silver_df: DataFrame, analysis_date: str = "2026-09-01") -> DataFrame:
    """
    🥈➔🥇 [Gold Aggregation] Silver 테이블 ➔ Gold Executive RFM Business Mart.

    결제(PAYMENT) 이벤트만 집계하여 고객별 RFM 지표와 세그먼트 등급을 산출합니다.
    """
    print("=" * 75)
    print("🥈➔🥇 [Gold Aggregation] Silver 테이블 ➔ Gold Executive RFM Mart")
    print("=" * 75)

    payments = silver_df.filter(F.col("event_type") == "PAYMENT")

    gold_df = (
        payments.groupBy("user_id")
        .agg(
            F.count("*").alias("frequency"),                 # F: 구매 빈도
            F.sum("amount_krw").alias("monetary"),           # M: 총 구매 금액
            F.max("event_date").alias("last_purchase_date"),
        )
        # R: 분석 기준일 - 마지막 구매일 (경과 일수)
        .withColumn(
            "recency_days",
            F.datediff(F.lit(analysis_date).cast("date"), F.col("last_purchase_date")),
        )
        .withColumn(
            "customer_tier",
            F.when(F.col("monetary") >= 100000, "VIP")
             .when(F.col("frequency") >= 2, "LOYAL")
             .otherwise("STANDARD"),
        )
        .select(
            "user_id", "recency_days", "frequency", "monetary",
            "last_purchase_date", "customer_tier",
        )
        .orderBy(F.col("monetary").desc())
    )

    print(f"✅ Gold RFM 마트 집계 완료: {gold_df.count()}개 고객 세그먼트 생성 "
          f"(분석 기준일 {analysis_date})")
    return gold_df


def write_gold_parquet(gold_df: DataFrame, output_path: str) -> None:
    """🥇 실제 df.write 로 Gold 마트를 Parquet(컬럼너 포맷)으로 적재."""
    gold_df.write.mode("overwrite").parquet(output_path)
    print(f"💾 [df.write] Gold 마트 Parquet 적재 완료 → {output_path}")


def main():
    from importlib import import_module
    import sys
    sys.path.append(os.path.dirname(__file__))
    bronze_mod = import_module("01_bronze_to_silver_curation")

    spark = create_spark_session()
    try:
        with tempfile.TemporaryDirectory() as tmp:
            # 실제 Bronze ➔ Silver 산출물을 입력으로 사용
            raw_path = os.path.join(tmp, "bronze_raw_logs.json")
            bronze_mod._write_sample_bronze_logs(raw_path)
            bronze_df = bronze_mod.read_bronze(spark, raw_path)
            silver_df = bronze_mod.curate_bronze_to_silver(bronze_df)

            gold_df = build_gold_rfm_mart(silver_df)

            print("\n📊 [Gold Customer RFM Mart 미리보기]")
            gold_df.show(truncate=False)

            gold_out = os.path.join(tmp, "gold_rfm_mart")
            write_gold_parquet(gold_df, gold_out)

            # 적재 검증: 다시 읽어 건수 확인
            reloaded = spark.read.parquet(gold_out)
            print(f"🔍 적재 검증: Parquet 재조회 {reloaded.count()}건 확인")
    finally:
        spark.stop()

    print("\n🎉 Level 2 - 02 실습 완료!")


if __name__ == "__main__":
    main()
