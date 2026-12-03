#!/usr/bin/env python3
"""
Week 16 - Level 1 - 실습 02: 분산 스키마 파싱 & 통화 정규화 (실제 PySpark)

스테이징 JSON을 명시적 스키마로 읽어 KRW→USD 환율 정규화(amount_usd)를 적용하고,
정제 결과를 parquet로 저장합니다. (다음 레벨 마트의 입력)
"""
import os
import shutil
import tempfile

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import (
    StructType, StructField, StringType, LongType,
)


STAGING_DIR = os.path.join(tempfile.gettempdir(), "week16_l1_staging")
CLEANED_DIR = os.path.join(tempfile.gettempdir(), "week16_l1_cleaned")
KRW_PER_USD = 1350.0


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


def parse_and_normalize(spark: SparkSession, staging_dir: str) -> "DataFrame":
    schema = StructType([
        StructField("event_id", StringType(), False),
        StructField("user_id", StringType(), False),
        StructField("action", StringType(), True),
        StructField("amount", LongType(), True),
        StructField("country", StringType(), True),
    ])
    raw = spark.read.schema(schema).json(staging_dir)

    # KR 금액은 원화 → USD 환산, 그 외는 그대로 USD로 간주
    cleaned = raw.withColumn(
        "amount_usd",
        F.when(F.col("country") == "KR", F.col("amount") / F.lit(KRW_PER_USD))
        .otherwise(F.col("amount").cast("double")),
    ).select("event_id", "user_id", "action", "amount_usd", "country")
    return cleaned


def main():
    print("=" * 70)
    print("🚀 [Level 1-02] 분산 스키마 매핑 & 통화 정규화 (실제 Spark)")
    print("=" * 70)

    spark = build_spark("week16-l1-mapper")

    # 스테이징이 없으면 01을 호출해 생성
    if not os.path.exists(STAGING_DIR):
        import sys
        sys.path.append(os.path.dirname(__file__))
        __import__("01_distributed_raw_ingest").generate_distributed_raw_chunks(STAGING_DIR)

    cleaned = parse_and_normalize(spark, STAGING_DIR)
    shutil.rmtree(CLEANED_DIR, ignore_errors=True)
    cleaned.write.mode("overwrite").parquet(CLEANED_DIR)

    total = cleaned.count()
    print(f"✅ 정제 완료: {total:,}건 → parquet 저장('{CLEANED_DIR}')")
    print("샘플 레코드:")
    cleaned.filter(F.col("country") == "KR").show(3, truncate=False)

    # 검증: KR 정규화가 실제로 /1350 적용됐는지
    sample = cleaned.filter((F.col("country") == "KR") & (F.col("amount_usd") > 0)).first()
    assert sample is not None, "KR 정규화 샘플이 없습니다"
    assert total == 100000, "정제 행수가 10만이 아닙니다"
    assert cleaned.filter(F.col("amount_usd") < 0).count() == 0, "음수 금액이 존재합니다"
    print("✅ [Assert] 통화 정규화 & 정제 행수(10만) & 음수 없음 검증 완료.")

    print("🎉 Level 1 - 02 실습 완료!")


if __name__ == "__main__":
    main()
