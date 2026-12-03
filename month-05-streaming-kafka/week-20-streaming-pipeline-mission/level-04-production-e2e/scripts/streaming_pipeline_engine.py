#!/usr/bin/env python3
"""Week 20 - Level 4 - 종합 미션 엔진: 실시간 Kafka → Spark Fraud Detection → 레이크하우스 싱크

REAL end-to-end 엔진:
  (a) Kafka 토픽 보장(생성)
  (b) confluent-kafka 로 이벤트 배치를 실제 브로커에 방출
  (c) Spark Structured Streaming (readStream → 워터마크 이상거래 판정 → foreachBatch)
      으로 정상 주문과 이상 거래 알림을 SQLite 레이크하우스에 durable 하게 적재
  (d) 지표(processed_count, fraud_count, latency_ms) 반환

shell 러너(run_e2e_streaming_mission.sh)에서 import 하여 구동한다.
"""
import json
import sqlite3
import time
from datetime import datetime, timezone

from confluent_kafka import Producer
from confluent_kafka.admin import AdminClient, NewTopic
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, from_json, when
from pyspark.sql.types import IntegerType, StringType, StructField, StructType

BOOTSTRAP = "localhost:9092"
TOPIC = "w20.clickstream"
HIGH_THRESHOLD = 1_000_000

SCHEMA = StructType([
    StructField("order_id", StringType()), StructField("user_id", StringType()),
    StructField("amount", IntegerType()), StructField("country", StringType()),
    StructField("event_type", StringType()), StructField("timestamp", StringType()),
])


class RealTimeStreamingPipelineEngine:
    def __init__(self, db_path: str = "/tmp/w20_lakehouse.db",
                 bootstrap: str = BOOTSTRAP, topic: str = TOPIC,
                 checkpoint: str = "/tmp/w20_chk/e2e_engine"):
        self.db_path = db_path
        self.bootstrap = bootstrap
        self.topic = topic
        self.checkpoint = checkpoint

    # (a) 토픽 보장 -----------------------------------------------------------
    def ensure_topics(self, partitions: int = 3, recreate: bool = True):
        admin = AdminClient({"bootstrap.servers": self.bootstrap})
        existing = admin.list_topics(timeout=10).topics
        if recreate and self.topic in existing:
            for _, f in admin.delete_topics([self.topic]).items():
                try:
                    f.result()
                except Exception:
                    pass
            time.sleep(2)
            existing = admin.list_topics(timeout=10).topics
        if self.topic not in existing:
            for _ in range(15):
                try:
                    for _, f in admin.create_topics(
                            [NewTopic(self.topic, num_partitions=partitions, replication_factor=1)]).items():
                        f.result()
                    break
                except Exception:
                    time.sleep(1)
            time.sleep(1)
        print(f"  ✅ 토픽 '{self.topic}' 준비 완료 (partitions={partitions})")

    # 싱크 스키마 초기화 -----------------------------------------------------
    def init_sink(self):
        conn = sqlite3.connect(self.db_path)
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS realtime_orders_mart (
                order_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                amount INT NOT NULL,
                country TEXT,
                is_fraud INTEGER DEFAULT 0,
                event_time TIMESTAMP NOT NULL,
                sink_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS fraud_alerts (
                order_id TEXT PRIMARY KEY,
                user_id TEXT,
                amount INT,
                country TEXT,
                fraud_reason TEXT,
                event_time TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS streaming_metrics (
                batch_id INT PRIMARY KEY,
                processed_count INT,
                fraud_count INT,
                clean_count INT,
                latency_ms REAL
            );
        """)
        conn.commit()
        conn.close()

    # (b) 이벤트 방출 --------------------------------------------------------
    def produce_events(self, events: list) -> int:
        producer = Producer({"bootstrap.servers": self.bootstrap, "acks": "all",
                             "enable.idempotence": True})
        for ev in events:
            producer.produce(self.topic, key=ev["user_id"].encode(),
                             value=json.dumps(ev).encode())
        remaining = producer.flush(20)
        assert remaining == 0, "⚠️ 이벤트 방출 flush 실패"
        print(f"  ✅ 이벤트 {len(events)}건 Kafka 방출 완료")
        return len(events)

    # (c)+(d) Spark 스트리밍 잡 구동 → 적재 + 지표 반환 ----------------------
    def run_streaming_job(self) -> dict:
        import shutil
        shutil.rmtree(self.checkpoint, ignore_errors=True)
        self.init_sink()

        spark = (SparkSession.builder.appName("w20-e2e-engine").master("local[2]")
                 .config("spark.jars.packages", "org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.1")
                 .config("spark.sql.shuffle.partitions", "4").getOrCreate())
        spark.sparkContext.setLogLevel("WARN")

        raw = (spark.readStream.format("kafka")
               .option("kafka.bootstrap.servers", self.bootstrap)
               .option("subscribe", self.topic)
               .option("startingOffsets", "earliest").load())

        parsed = (raw.select(from_json(col("value").cast("string"), SCHEMA).alias("e")).select("e.*")
                  .withColumn("event_time", col("timestamp").cast("timestamp")))

        # 워터마크(늦게 도착하는 이벤트 허용) + 이상거래 판정
        judged = (parsed.withWatermark("event_time", "2 minutes")
                  .withColumn("fraud_reason",
                      when(col("amount") < 0, "NEGATIVE_AMOUNT")
                      .when(col("amount") >= HIGH_THRESHOLD, "HIGH_VALUE")
                      .when(col("country") != "KR", "OVERSEAS_HIGH_RISK")
                      .otherwise(None))
                  .withColumn("is_fraud", col("fraud_reason").isNotNull()))

        metrics = {"processed_count": 0, "fraud_count": 0, "clean_count": 0, "latency_ms": 0.0}
        t0 = time.perf_counter()

        def persist_batch(bdf, bid):
            rows = bdf.collect()
            if not rows:
                return
            conn = sqlite3.connect(self.db_path)
            cur = conn.cursor()
            clean, fraud = [], []
            for r in rows:
                if r["is_fraud"]:
                    fraud.append((r["order_id"], r["user_id"], r["amount"], r["country"],
                                  r["fraud_reason"], r["timestamp"]))
                else:
                    clean.append((r["order_id"], r["user_id"], r["amount"], r["country"],
                                  0, r["timestamp"]))
            # 정상 주문 → mart 멱등 적재
            cur.executemany("""
                INSERT INTO realtime_orders_mart (order_id, user_id, amount, country, is_fraud, event_time)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(order_id) DO UPDATE SET amount=excluded.amount;
            """, clean)
            # 이상 거래 → alerts 멱등 적재
            cur.executemany("""
                INSERT INTO fraud_alerts (order_id, user_id, amount, country, fraud_reason, event_time)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(order_id) DO NOTHING;
            """, fraud)
            conn.commit()
            conn.close()
            metrics["processed_count"] += len(rows)
            metrics["fraud_count"] += len(fraud)
            metrics["clean_count"] += len(clean)
            print(f"    🔄 Batch#{bid}: 처리 {len(rows)} (정상 {len(clean)} / 이상 {len(fraud)})")

        q = (judged.writeStream.foreachBatch(persist_batch)
             .option("checkpointLocation", self.checkpoint)
             .trigger(availableNow=True).start())
        q.awaitTermination()

        metrics["latency_ms"] = round((time.perf_counter() - t0) * 1000, 1)

        # 지표를 durable 하게 기록
        conn = sqlite3.connect(self.db_path)
        conn.execute("INSERT OR REPLACE INTO streaming_metrics VALUES (?,?,?,?,?)",
                     (1, metrics["processed_count"], metrics["fraud_count"],
                      metrics["clean_count"], metrics["latency_ms"]))
        conn.commit()
        conn.close()

        spark.stop()
        return metrics

    # 편의: 전체 파이프라인 한 번에 구동 ------------------------------------
    def run(self, events: list) -> dict:
        print("🌟 [E2E Engine] (a) 토픽 보장")
        self.ensure_topics()
        print("🌟 [E2E Engine] (b) 이벤트 Kafka 방출")
        self.produce_events(events)
        print("🌟 [E2E Engine] (c) Spark 스트리밍 이상거래 탐지 → 레이크하우스 적재")
        metrics = self.run_streaming_job()
        print(f"🌟 [E2E Engine] (d) 지표: {metrics}")
        return metrics


def build_sample_events() -> list:
    """정상 + 음수/고액/해외 이상 거래가 섞인 샘플 이벤트 세트."""
    now = datetime.now(timezone.utc).isoformat()
    base = [
        {"order_id": "LIVE-101", "user_id": "U1", "amount": 45_000, "country": "KR"},
        {"order_id": "LIVE-102", "user_id": "U2", "amount": -999, "country": "KR"},      # 이상: 음수
        {"order_id": "LIVE-103", "user_id": "U3", "amount": 120_000, "country": "KR"},
        {"order_id": "LIVE-104", "user_id": "U4", "amount": 2_500_000, "country": "KR"}, # 이상: 고액
        {"order_id": "LIVE-105", "user_id": "U5", "amount": 88_000, "country": "US"},    # 이상: 해외
        {"order_id": "LIVE-106", "user_id": "U6", "amount": 32_000, "country": "KR"},
    ]
    for e in base:
        e.update({"event_type": "PAYMENT", "ip_address": "10.0.0.9",
                  "device_type": "web", "timestamp": now})
    return base


if __name__ == "__main__":
    engine = RealTimeStreamingPipelineEngine()
    engine.run(build_sample_events())
