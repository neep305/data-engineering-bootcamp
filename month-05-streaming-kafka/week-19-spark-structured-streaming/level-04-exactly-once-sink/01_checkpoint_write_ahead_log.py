#!/usr/bin/env python3
"""Week 19 - Level 4 - 실습 01: WAL & Checkpoint 기반 무손실 장애 복구"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _common import build_spark, fresh_dir, clean_dir, seed_topic, produce_json, KAFKA_BOOTSTRAP

from pyspark.sql.functions import col, from_json
from pyspark.sql.types import StructType, StructField, StringType

TOPIC = "w19.checkpoint"
CHK = "/tmp/w19_chk_l4_01"

SCHEMA = StructType([StructField("order_id", StringType())])

# foreachBatch 가 실제로 처리한 order_id 를 실행별로 수집
PROCESSED = {"run1": [], "run2": []}
_CURRENT = {"run": None}


def _sink(batch_df, batch_id):
    ids = [r["order_id"] for r in batch_df.select("order_id").collect()]
    PROCESSED[_CURRENT["run"]].extend(ids)


def run_stream(spark):
    parsed = (
        spark.readStream.format("kafka")
        .option("kafka.bootstrap.servers", KAFKA_BOOTSTRAP)
        .option("subscribe", TOPIC)
        .option("startingOffsets", "earliest")
        .load()
        .selectExpr("CAST(value AS STRING) AS json_str")
        .select(from_json(col("json_str"), SCHEMA).alias("e"))
        .select("e.order_id")
    )
    q = (
        parsed.writeStream.foreachBatch(_sink)
        .option("checkpointLocation", CHK)  # WAL: 오프셋/커밋 로그를 영구 기록
        .trigger(availableNow=True)
        .start()
    )
    q.awaitTermination()


def main():
    print("=" * 75)
    print("🚀 [Checkpoint & WAL] 커밋된 오프셋부터 재개하는 무손실 복구 (REAL pyspark)")
    print("=" * 75)

    # 1) 첫 배치 데이터 시딩 후 처리 -> 오프셋/커밋이 체크포인트에 기록됨
    batch1 = [{"order_id": f"O{i}"} for i in range(1, 4)]  # O1,O2,O3
    seed_topic(TOPIC, batch1, key_field="order_id")

    spark = build_spark("w19-l4-01-checkpoint")
    fresh_dir(CHK)

    print("\n📌 [1차 실행] O1~O3 처리 -> checkpoint/offsets, checkpoint/commits 에 진행상황 영구 기록")
    _CURRENT["run"] = "run1"
    run_stream(spark)
    print(f"   run1 처리: {PROCESSED['run1']}")

    offsets_dir = os.path.join(CHK, "offsets")
    commits_dir = os.path.join(CHK, "commits")
    print(f"💾 WAL 확인 offsets={sorted(os.listdir(offsets_dir))} commits={sorted(os.listdir(commits_dir))}")
    assert os.listdir(offsets_dir), "offsets WAL 미기록"
    assert os.listdir(commits_dir), "commits WAL 미기록"

    # 2) 애플리케이션 재시작 시나리오: 새 데이터 추가 후 동일 체크포인트로 재개
    print("\n💥 [Crash & Restart] 동일 체크포인트로 재시작 -> 커밋된 오프셋 이후만 처리해야 함")
    batch2 = [{"order_id": f"O{i}"} for i in range(4, 7)]  # O4,O5,O6 (신규)
    produce_json(TOPIC, batch2, key_field="order_id")

    _CURRENT["run"] = "run2"
    run_stream(spark)
    print(f"   run2 처리: {PROCESSED['run2']}")

    # 재개 검증: run2 는 신규 O4~O6 만 처리(O1~O3 재처리 없음)
    assert sorted(PROCESSED["run2"]) == ["O4", "O5", "O6"], \
        f"재개 오류: 이전 배치를 재처리했거나 누락됨 -> {PROCESSED['run2']}"
    all_processed = PROCESSED["run1"] + PROCESSED["run2"]
    assert sorted(all_processed) == ["O1", "O2", "O3", "O4", "O5", "O6"], \
        f"전체 처리 불일치: {all_processed}"
    assert len(all_processed) == len(set(all_processed)), "중복 처리 발생(재처리)"
    print("✅ run2 는 신규 O4~O6 만 처리, O1~O3 재처리 없음 -> 커밋 오프셋부터 정확히 재개(exactly-once 소비)")

    spark.stop()
    clean_dir(CHK)
    print("\n🎉 Level 4 - 01 실습 완료!")


if __name__ == "__main__":
    main()
