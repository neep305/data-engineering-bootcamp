#!/usr/bin/env python3
"""
Week 16 - Level 1 - 실습 01: 분산 원천 데이터 병렬 인제스천 (실제 PySpark)

실제 Spark DataFrame으로 이벤트 데이터를 생성하고 num_chunks개 파티션으로 분할해
JSON 파일로 병렬 저장합니다. (getNumPartitions / 실제 파일 수 확인)
"""
import os
import shutil
import tempfile

from pyspark.sql import SparkSession
from pyspark.sql import functions as F


# 01(쓰기)과 02(읽기)가 공유하는 스테이징 경로
STAGING_DIR = os.path.join(tempfile.gettempdir(), "week16_l1_staging")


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


def generate_distributed_raw_chunks(output_dir: str = STAGING_DIR, num_chunks: int = 4) -> str:
    spark = build_spark("week16-l1-ingest")
    shutil.rmtree(output_dir, ignore_errors=True)

    # 10만 건 이벤트, U101에 구매가 몰리는 약한 스큐 포함
    n = 100000
    df = spark.range(0, n).select(
        F.concat(F.lit("EVT-"), F.col("id")).alias("event_id"),
        F.when(F.col("id") % 5 == 0, F.lit("U101"))
        .otherwise(F.concat(F.lit("U"), (F.col("id") % 500 + 200).cast("string")))
        .alias("user_id"),
        F.when(F.col("id") % 3 == 0, F.lit("PURCHASE")).otherwise(F.lit("CLICK")).alias("action"),
        F.when(F.col("id") % 3 == 0, (F.col("id") % 1000 + 1) * 100).otherwise(F.lit(0)).alias("amount"),
        F.when(F.col("id") % 2 == 0, F.lit("KR")).otherwise(F.lit("US")).alias("country"),
    )

    # num_chunks개 파티션으로 분할하여 JSON 파일 병렬 저장
    df.repartition(num_chunks).write.mode("overwrite").json(output_dir)

    part_files = [f for f in os.listdir(output_dir) if f.startswith("part-")]
    print(f"📦 [Distributed Ingest] {n:,}건을 {num_chunks}개 파티션 JSON으로 저장 → '{output_dir}'")
    print(f"   생성된 part-* 파일 수: {len(part_files)}")
    return output_dir


def main():
    print("=" * 70)
    print("🚀 [Level 1-01] 대용량 분산 원천 데이터 병렬 인제스천 (실제 Spark)")
    print("=" * 70)

    num_chunks = 4
    out = generate_distributed_raw_chunks(STAGING_DIR, num_chunks=num_chunks)

    spark = build_spark("week16-l1-ingest")
    reloaded = spark.read.json(out)
    print(f"🔁 재로딩 검증: {reloaded.count():,}건, 파티션 수 {reloaded.rdd.getNumPartitions()}")

    part_files = [f for f in os.listdir(out) if f.startswith("part-")]
    assert reloaded.count() == 100000, "인제스천 행수가 10만이 아닙니다"
    assert len(part_files) == num_chunks, f"파티션 파일 수 불일치: {len(part_files)} != {num_chunks}"
    print("✅ [Assert] 분산 저장 행수(10만) & 파티션 파일 수 검증 완료.")

    print("🎉 Level 1 - 01 실습 완료!")


if __name__ == "__main__":
    main()
