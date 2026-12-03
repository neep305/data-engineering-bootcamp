#!/usr/bin/env python3
"""Week 20 - Level 3 - 실습 02: 이벤트 발생 ➔ 싱크 도달 지연시간(Latency) 측정"""
import json
import time
from datetime import datetime, timezone

from confluent_kafka import Producer
from confluent_kafka.admin import AdminClient, NewTopic
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, current_timestamp, from_json
from pyspark.sql.types import IntegerType, StringType, StructField, StructType

BOOTSTRAP = "localhost:9092"
TOPIC = "w20.latency"
N_EVENTS = 50
# 첫 마이크로배치는 Spark 콜드스타트(JVM/executor 준비) 지연이 포함되므로 임계치를 넉넉히 잡는다.
SLA_MS = 30000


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


def seed(bootstrap: str, topic: str) -> int:
    """이벤트에 '발생 시각(produce-time ISO)' 을 실어 보낸다 → 싱크에서 지연 계산."""
    producer = Producer({"bootstrap.servers": bootstrap, "acks": "all"})
    for i in range(N_EVENTS):
        ev = {"order_id": f"LAT-{i:03d}", "user_id": f"U-{i}", "amount": 1000,
              "country": "KR", "event_type": "PAYMENT",
              "timestamp": datetime.now(timezone.utc).isoformat()}
        producer.produce(topic, value=json.dumps(ev).encode())
        producer.poll(0)
    producer.flush(15)
    print(f"  📤 시드 {N_EVENTS}건 방출 (각 이벤트에 발생 시각 embed)")
    return N_EVENTS


def percentile(sorted_vals, pct):
    if not sorted_vals:
        return 0.0
    k = (len(sorted_vals) - 1) * (pct / 100.0)
    lo = int(k)
    hi = min(lo + 1, len(sorted_vals) - 1)
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (k - lo)


def main():
    print("=" * 75)
    print("⏱️ [Latency SLA Monitor] 이벤트 발생 ➔ 싱크 도달 E2E 지연시간 측정")
    print("=" * 75)

    recreate_topic(BOOTSTRAP, TOPIC)
    expected = seed(BOOTSTRAP, TOPIC)

    spark = (SparkSession.builder.appName("w20-latency-monitor").master("local[2]")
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

    latencies = []

    def measure_batch(bdf, bid):
        # 싱크 도달 시각(current_timestamp) - 이벤트 발생 시각(event_time) = E2E 지연(ms)
        # timestamp→double 캐스팅은 마이크로초 소수부까지 보존 → 밀리초 정밀도 지연 측정
        enriched = bdf.withColumn(
            "latency_ms",
            (current_timestamp().cast("double") - col("timestamp").cast("timestamp").cast("double")) * 1000
        )
        for r in enriched.select("latency_ms").collect():
            if r["latency_ms"] is not None:
                latencies.append(float(r["latency_ms"]))

    q = (parsed.writeStream.foreachBatch(measure_batch)
         .trigger(availableNow=True).start())
    q.awaitTermination()

    assert latencies, "⚠️ 지연시간이 하나도 기록되지 않았습니다."
    assert len(latencies) == expected, f"⚠️ 측정 건수 불일치: {len(latencies)} != {expected}"
    assert all(v >= 0 for v in latencies), "⚠️ 음수 지연시간 존재 (시계 오류)"

    sv = sorted(latencies)
    avg = sum(sv) / len(sv)
    p95 = percentile(sv, 95)
    p99 = percentile(sv, 99)

    print(f"\n📊 측정 건수: {len(sv)}건")
    print("💡 참고: 첫 배치 지연에는 Spark 콜드스타트(JVM/executor 준비) 시간이 포함됩니다.")
    print(f"⚡ 평균 Latency : {avg:.1f} ms")
    print(f"⚡ p95 Latency  : {p95:.1f} ms")
    print(f"⚡ p99 Latency  : {p99:.1f} ms")
    print(f"⚡ 최대 Latency : {sv[-1]:.1f} ms")
    if p99 < SLA_MS:
        print(f"  🟢 [SLA PASS] p99 지연 {p99:.1f}ms < {SLA_MS}ms")
    else:
        print(f"  ⚠️ [SLA WARN] p99 지연 {p99:.1f}ms 임계치 초과")

    print("✅ [PASS] 지연시간 측정 + p95/p99 집계 완료 (모두 비음수)!")
    spark.stop()
    print("🎉 Level 3 - 02 실습 완료!")


if __name__ == "__main__":
    main()
