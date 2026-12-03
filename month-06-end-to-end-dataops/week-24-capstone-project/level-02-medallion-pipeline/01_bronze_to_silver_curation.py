#!/usr/bin/env python3
"""
Week 24 - Level 2 - 실습 01: Bronze ➔ Silver 레이어 정제 (Curation & Typing)

[실무 아키텍처] 실제 Apache Spark (PySpark 3.5.1, local[*] 모드) DataFrame 잡으로
비구조화 Bronze 원천 로그(JSON)를 읽어 Silver 정제 테이블로 변환합니다.
 - Bronze : Kafka/파일에서 수집한 원천 JSON 로그를 스키마 강제 없이 그대로 적재
 - Silver : 타입 캐스팅 + 불량 레코드 격리(Quarantine) + 중복 제거(Dedup) 수행

※ 로컬 학습용이라 별도 클러스터 없이 `local[*]` 로 실제 Spark 엔진이 구동됩니다.
"""
import os
import tempfile

from pyspark.sql import SparkSession, DataFrame
from pyspark.sql import functions as F
from pyspark.sql.types import (
    StructType, StructField, StringType,
)


def create_spark_session(app_name: str = "capstone-bronze-to-silver") -> SparkSession:
    """로컬 모드(local[*]) 실제 SparkSession 생성."""
    spark = (
        SparkSession.builder
        .master("local[*]")
        .appName(app_name)
        # 로컬 학습 환경이므로 셔플 파티션 수를 작게 잡아 오버헤드를 줄입니다.
        .config("spark.sql.shuffle.partitions", "4")
        .config("spark.ui.showConsoleProgress", "false")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("WARN")
    return spark


def read_bronze(spark: SparkSession, raw_json_path: str) -> DataFrame:
    """
    🥉 [Bronze Layer] 비구조화 원천 JSON 로그를 DataFrame 으로 수집.

    스키마를 느슨하게(모두 String) 강제하여, 원천의 지저분한 값
    (문자열 금액, 결측 user_id 등)을 손실 없이 그대로 적재합니다.
    """
    bronze_schema = StructType([
        StructField("event_id", StringType(), True),
        StructField("user_id", StringType(), True),
        StructField("event_type", StringType(), True),
        StructField("amount", StringType(), True),      # 원천은 문자열 금액
        StructField("event_time", StringType(), True),
    ])
    # multiLine=false : 한 줄에 하나의 JSON 객체(JSON Lines) 포맷
    return spark.read.schema(bronze_schema).json(raw_json_path)


def curate_bronze_to_silver(bronze_df: DataFrame) -> DataFrame:
    """
    🥉➔🥈 [Medallion Curation] Bronze 원천 로그 ➔ Silver 정제 테이블 변환.

    실무 품질 게이트:
      1. 타입 캐스팅   : amount(String) ➔ IntegerType
      2. 불량 격리     : user_id 결측 / amount 음수·비정상 값 제거
      3. 표준화        : event_type 대문자, event_date 파생
      4. 중복 제거     : event_id 기준 Dedup (멱등성 보장)
    """
    print("=" * 75)
    print("🥉➔🥈 [Medallion Curation] Bronze 원천 로그 ➔ Silver 정제 테이블 변환")
    print("=" * 75)

    bronze_count = bronze_df.count()

    typed = (
        bronze_df
        .withColumn("amount_krw", F.col("amount").cast("int"))
        .withColumn("event_type", F.upper(F.col("event_type")))
        .withColumn("event_date", F.to_date(F.col("event_time").substr(1, 10)))
    )

    # 품질 게이트: 유효 레코드만 통과
    valid = typed.filter(
        (F.col("user_id").isNotNull())
        & (F.col("amount_krw").isNotNull())
        & (F.col("amount_krw") >= 0)
        & (F.col("event_date").isNotNull())
    )

    # event_id 기준 중복 제거 (재실행 멱등성)
    silver_df = (
        valid
        .withColumn("is_refund", F.when(F.col("event_type") == "REFUND", 1).otherwise(0))
        .dropDuplicates(["event_id"])
        .select("event_id", "user_id", "event_type", "amount_krw", "is_refund", "event_date")
    )

    silver_count = silver_df.count()
    quarantined = bronze_count - silver_count

    print(f"✅ 정제 완료: Bronze {bronze_count}건 ➔ Silver {silver_count}건 "
          f"(불량/중복 {quarantined}건 격리)")
    return silver_df


def _write_sample_bronze_logs(path: str) -> None:
    """학습용 샘플 원천 JSON 로그(JSON Lines) 파일 생성."""
    sample_lines = [
        '{"event_id": "B1", "user_id": "U1", "event_type": "payment", "amount": "50000", "event_time": "2026-08-30T10:00:00"}',
        '{"event_id": "B2", "user_id": null, "event_type": "payment", "amount": "30000", "event_time": "2026-08-30T10:05:00"}',   # 불량: user_id 결측
        '{"event_id": "B3", "user_id": "U1", "event_type": "payment", "amount": "70000", "event_time": "2026-08-30T11:00:00"}',
        '{"event_id": "B3", "user_id": "U1", "event_type": "payment", "amount": "70000", "event_time": "2026-08-30T11:00:00"}',   # 중복 event_id
        '{"event_id": "B4", "user_id": "U2", "event_type": "refund",  "amount": "-9999", "event_time": "2026-08-30T12:00:00"}',   # 불량: 음수 금액
    ]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(sample_lines) + "\n")


def main():
    spark = create_spark_session()
    try:
        with tempfile.TemporaryDirectory() as tmp:
            raw_path = os.path.join(tmp, "bronze_raw_logs.json")
            _write_sample_bronze_logs(raw_path)

            bronze_df = read_bronze(spark, raw_path)
            silver_df = curate_bronze_to_silver(bronze_df)

            print("\n📋 [Silver 정제 결과 미리보기]")
            silver_df.show(truncate=False)
    finally:
        spark.stop()

    print("\n🎉 Level 2 - 01 실습 완료!")


if __name__ == "__main__":
    main()
