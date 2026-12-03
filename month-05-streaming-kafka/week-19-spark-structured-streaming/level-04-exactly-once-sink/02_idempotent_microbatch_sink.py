#!/usr/bin/env python3
"""Week 19 - Level 4 - 실습 02: writeStream.foreachBatch 멱등적 UPSERT 적재"""
import os
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _common import build_spark, fresh_dir, clean_dir, seed_topic, KAFKA_BOOTSTRAP

from pyspark.sql.functions import col, from_json
from pyspark.sql.types import StructType, StructField, StringType, LongType

TOPIC = "w19.sink"
DB_PATH = "/tmp/w19_l4_02_sink.db"

SCHEMA = StructType([
    StructField("order_id", StringType()),
    StructField("user_id", StringType()),
    StructField("amount", LongType()),
])


def _init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS realtime_sales_sink (
            order_id TEXT PRIMARY KEY,
            user_id  TEXT,
            amount   INTEGER
        )
        """
    )
    conn.commit()
    conn.close()


def idempotent_upsert(batch_df, batch_id):
    """foreachBatch: dedup 키(order_id) 기준 멱등 UPSERT (재시도/재처리에도 중복 없음)."""
    rows = [(r["order_id"], r["user_id"], r["amount"]) for r in batch_df.collect()]
    conn = sqlite3.connect(DB_PATH)
    conn.executemany(
        """
        INSERT INTO realtime_sales_sink (order_id, user_id, amount)
        VALUES (?, ?, ?)
        ON CONFLICT(order_id) DO UPDATE SET
            user_id = excluded.user_id,
            amount  = excluded.amount
        """,
        rows,
    )
    conn.commit()
    conn.close()
    print(f"   ⚙️  batch #{batch_id}: {len(rows)}건 멱등 UPSERT")


def _sink_count():
    conn = sqlite3.connect(DB_PATH)
    n = conn.execute("SELECT COUNT(*) FROM realtime_sales_sink").fetchone()[0]
    conn.close()
    return n


def run_stream(spark, chk):
    fresh_dir(chk)
    parsed = (
        spark.readStream.format("kafka")
        .option("kafka.bootstrap.servers", KAFKA_BOOTSTRAP)
        .option("subscribe", TOPIC)
        .option("startingOffsets", "earliest")
        .load()
        .selectExpr("CAST(value AS STRING) AS json_str")
        .select(from_json(col("json_str"), SCHEMA).alias("e"))
        .select("e.*")
    )
    q = (
        parsed.writeStream.foreachBatch(idempotent_upsert)
        .option("checkpointLocation", chk)
        .trigger(availableNow=True)
        .start()
    )
    q.awaitTermination()


def main():
    print("=" * 75)
    print("🚀 [Idempotent Sink] foreachBatch UPSERT 로 Exactly-Once 효과 (REAL pyspark)")
    print("=" * 75)

    events = [
        {"order_id": "ORD-1", "user_id": "U1", "amount": 50000},
        {"order_id": "ORD-2", "user_id": "U2", "amount": 80000},
        {"order_id": "ORD-3", "user_id": "U3", "amount": 12000},
    ]
    seed_topic(TOPIC, events, key_field="order_id")

    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    _init_db()

    spark = build_spark("w19-l4-02-idempotent")

    print("\n📌 [1차 적재] 스트림 -> foreachBatch -> SQLite UPSERT")
    run_stream(spark, "/tmp/w19_chk_l4_02_a")
    n1 = _sink_count()
    print(f"   싱크 행 수: {n1}")
    assert n1 == 3, f"1차 적재 행 수 오류: {n1}"

    print("\n📌 [재처리 시뮬레이션] 새 체크포인트로 동일 데이터 전량 재처리(장애 후 재시도 상황)")
    run_stream(spark, "/tmp/w19_chk_l4_02_b")
    n2 = _sink_count()
    print(f"   재처리 후 싱크 행 수: {n2}")

    # 멱등 UPSERT + dedup 키 덕분에 재처리에도 행 수 불변(중복 없음) -> exactly-once 효과
    assert n2 == n1 == 3, f"중복 발생! 재처리 후 행 수가 증가함: {n1} -> {n2}"
    print(f"✅ 재처리에도 싱크 행 수 불변({n1} == {n2}) -> 멱등 싱크로 중복 제거(Exactly-Once effect) 확인")

    spark.stop()
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    clean_dir("/tmp/w19_chk_l4_02_a")
    clean_dir("/tmp/w19_chk_l4_02_b")
    print("\n🎉 Level 4 - 02 실습 완료!")


if __name__ == "__main__":
    main()
