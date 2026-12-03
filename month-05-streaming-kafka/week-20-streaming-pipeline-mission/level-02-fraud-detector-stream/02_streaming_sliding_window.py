#!/usr/bin/env python3
"""Week 20 - Level 2 - 실습 02: 1분 슬라이딩 윈도우 내 다중 결제(도용) 탐지"""
import json
import time
from datetime import datetime, timedelta, timezone

from confluent_kafka import Producer
from confluent_kafka.admin import AdminClient, NewTopic
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, from_json, window
from pyspark.sql.types import IntegerType, StringType, StructField, StructType

BOOTSTRAP = "localhost:9092"
TOPIC = "w20.payments"
BURST_THRESHOLD = 4  # 1분 윈도우 내 4회 이상 결제 → 카드 도용 의심

# 결정론적 이벤트 시각(시간 압축): 고정 기준시각 + 초 오프셋
BASE = datetime(2026, 9, 4, 0, 0, 0, tzinfo=timezone.utc)
# HACKER-1: 40초 안에 5회 급속 결제 → 동일 1분 윈도우에 집중 (도용 패턴)
# NORMAL-1: 단 1회 정상 결제
SEED = (
    [("HACKER-1", BASE + timedelta(seconds=s)) for s in (0, 8, 16, 24, 32)]
    + [("NORMAL-1", BASE + timedelta(seconds=5))]
)


def recreate_topic(bootstrap: str, topic: str, partitions: int = 1):
    admin = AdminClient({"bootstrap.servers": bootstrap})
    if topic in admin.list_topics(timeout=10).topics:
        for _, f in admin.delete_topics([topic]).items():
            try:
                f.result()
            except Exception:
                pass
        time.sleep(2)
    for _ in range(15):
        try:
            for _, f in admin.create_topics(
                    [NewTopic(topic, num_partitions=partitions, replication_factor=1)]).items():
                f.result()
            break
        except Exception:
            time.sleep(1)
    time.sleep(1)


def seed(bootstrap: str, topic: str):
    producer = Producer({"bootstrap.servers": bootstrap, "acks": "all", "enable.idempotence": True})
    for i, (uid, ts) in enumerate(SEED):
        ev = {"order_id": f"PAY-{i:03d}", "user_id": uid, "amount": 30_000,
              "country": "KR", "event_type": "PAYMENT",
              "timestamp": ts.isoformat()}
        producer.produce(topic, value=json.dumps(ev).encode())
    producer.flush(10)
    print(f"  📤 시드 {len(SEED)}건 (HACKER-1 5회 급속결제 + NORMAL-1 1회)")


def main():
    print("=" * 75)
    print("🚀 [Sliding Window Fraud] 1분 슬라이딩 윈도우 내 다중 결제(카드 도용) 탐지")
    print("=" * 75)

    recreate_topic(BOOTSTRAP, TOPIC)
    seed(BOOTSTRAP, TOPIC)

    spark = (SparkSession.builder.appName("w20-sliding-window").master("local[2]")
             .config("spark.jars.packages", "org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.1")
             .config("spark.sql.shuffle.partitions", "4").getOrCreate())
    spark.sparkContext.setLogLevel("WARN")

    schema = StructType([
        StructField("order_id", StringType()), StructField("user_id", StringType()),
        StructField("amount", IntegerType()), StructField("country", StringType()),
        StructField("event_type", StringType()), StructField("timestamp", StringType()),
    ])

    raw = (spark.readStream.format("kafka")
           .option("kafka.bootstrap.servers", BOOTSTRAP)
           .option("subscribe", TOPIC)
           .option("startingOffsets", "earliest").load())

    parsed = (raw.select(from_json(col("value").cast("string"), schema).alias("e")).select("e.*")
              .withColumn("event_time", col("timestamp").cast("timestamp")))

    # 워터마크 + 1분 슬라이딩 윈도우(30초 slide) 로 사용자별 결제 횟수 집계
    windowed = (parsed
                .withWatermark("event_time", "2 minutes")
                .groupBy(window(col("event_time"), "1 minute", "30 seconds"), col("user_id"))
                .count())

    q = (windowed.writeStream.format("memory").queryName("win_counts")
         .outputMode("update").trigger(availableNow=True).start())
    q.awaitTermination()

    rows = spark.sql("""
        SELECT user_id, MAX(count) AS max_in_window
        FROM win_counts GROUP BY user_id
    """).collect()
    max_by_user = {r["user_id"]: r["max_in_window"] for r in rows}

    print("\n📊 사용자별 단일 윈도우 최대 결제 횟수:")
    flagged = set()
    for uid, cnt in sorted(max_by_user.items()):
        if cnt >= BURST_THRESHOLD:
            flagged.add(uid)
            print(f"  🚨 [카드 도용 의심] {uid}: 1분 윈도우 내 {cnt}회 급속 결제 → 계정 임시 동결 신호")
        else:
            print(f"  🟢 {uid}: 정상 패턴 (최대 {cnt}회)")

    assert "HACKER-1" in flagged, "⚠️ 도용 패턴(HACKER-1) 미탐지"
    assert "NORMAL-1" not in flagged, "⚠️ 정상 사용자(NORMAL-1) 오탐"
    print(f"\n✅ [PASS] 도용 계정 {sorted(flagged)} 탐지, 정상 사용자 오탐 없음!")

    spark.stop()
    print("🎉 Level 2 - 02 실습 완료!")


if __name__ == "__main__":
    main()
