#!/usr/bin/env python3
"""Week 20 - Level 2 - 실습 01: 음수 결제 및 고액 이상 거래 실시간 필터링"""
import json
import time
from datetime import datetime, timezone

from confluent_kafka import Producer
from confluent_kafka.admin import AdminClient, NewTopic
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, from_json, when
from pyspark.sql.types import (IntegerType, StringType, StructField, StructType)

BOOTSTRAP = "localhost:9092"
TOPIC = "w20.clickstream"
HIGH_THRESHOLD = 1_000_000

# 사전에 정답을 아는 시드 이벤트 (결정론적 assert 를 위해 고정 집합)
SEED_EVENTS = [
    {"order_id": "OK-1", "user_id": "U1", "amount": 50_000,    "country": "KR", "reason": None},
    {"order_id": "OK-2", "user_id": "U2", "amount": 199_000,   "country": "KR", "reason": None},
    {"order_id": "NEG-1", "user_id": "U3", "amount": -5_000,   "country": "KR", "reason": "NEGATIVE_AMOUNT"},
    {"order_id": "HIGH-1", "user_id": "U4", "amount": 1_500_000, "country": "KR", "reason": "HIGH_VALUE"},
    {"order_id": "GEO-1", "user_id": "U5", "amount": 80_000,   "country": "US", "reason": "OVERSEAS_HIGH_RISK"},
]
KNOWN_FRAUD = {e["order_id"] for e in SEED_EVENTS if e["reason"]}
KNOWN_CLEAN = {e["order_id"] for e in SEED_EVENTS if not e["reason"]}


def recreate_topic(bootstrap: str, topic: str, partitions: int = 1):
    """결정론적 실습을 위해 토픽을 삭제 후 재생성한다 (과거 데이터 제거)."""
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
    for e in SEED_EVENTS:
        ev = {
            "order_id": e["order_id"], "user_id": e["user_id"], "amount": e["amount"],
            "country": e["country"], "event_type": "PAYMENT",
            "ip_address": "10.0.0.1", "device_type": "web",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        producer.produce(topic, value=json.dumps(ev).encode())
    producer.flush(10)
    print(f"  📤 시드 {len(SEED_EVENTS)}건 방출 (정답 fraud={sorted(KNOWN_FRAUD)})")


def main():
    print("=" * 75)
    print("🚨 [Real-time Fraud Detector] 음수 · 고액 · 해외 이상 거래 실시간 필터링")
    print("=" * 75)

    recreate_topic(BOOTSTRAP, TOPIC)
    seed(BOOTSTRAP, TOPIC)

    spark = (SparkSession.builder.appName("w20-fraud-filter").master("local[2]")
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

    parsed = raw.select(from_json(col("value").cast("string"), schema).alias("e")).select("e.*")

    # 이상 거래 룰 판정
    flagged = (parsed
               .withColumn("fraud_reason",
                   when(col("amount") < 0, "NEGATIVE_AMOUNT")
                   .when(col("amount") >= HIGH_THRESHOLD, "HIGH_VALUE")
                   .when(col("country") != "KR", "OVERSEAS_HIGH_RISK")
                   .otherwise(None))
               .withColumn("is_fraud", col("fraud_reason").isNotNull()))

    alerts = flagged.filter(col("is_fraud"))

    q = (alerts.writeStream.format("memory").queryName("fraud_alerts")
         .outputMode("append").trigger(availableNow=True).start())
    q.awaitTermination()

    rows = spark.sql("SELECT order_id, amount, country, fraud_reason FROM fraud_alerts").collect()
    flagged_ids = {r["order_id"] for r in rows}

    print("\n📊 탐지된 이상 거래 알림:")
    for r in rows:
        print(f"  🛑 [FRAUD] {r['order_id']} amount={r['amount']} country={r['country']} → {r['fraud_reason']}")

    assert KNOWN_FRAUD.issubset(flagged_ids), f"⚠️ 놓친 이상 거래: {KNOWN_FRAUD - flagged_ids}"
    assert not (KNOWN_CLEAN & flagged_ids), f"⚠️ 정상 거래 오탐: {KNOWN_CLEAN & flagged_ids}"
    print(f"\n✅ [PASS] 이상 거래 {len(KNOWN_FRAUD)}건 전부 탐지, 정상 {len(KNOWN_CLEAN)}건 오탐 없음!")

    spark.stop()
    print("🎉 Level 2 - 01 실습 완료!")


if __name__ == "__main__":
    main()
