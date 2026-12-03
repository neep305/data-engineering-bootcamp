#!/usr/bin/env python3
"""Week 20 - Level 3 - 실습 01: 파티셔닝 기반 실시간 레이크하우스 테이블 적재"""
import json
import os
import shutil
import time
from datetime import datetime, timezone

from confluent_kafka import Producer
from confluent_kafka.admin import AdminClient, NewTopic
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, from_json
from pyspark.sql.types import IntegerType, StringType, StructField, StructType

BOOTSTRAP = "localhost:9092"
TOPIC = "w20.clickstream"
SINK_PATH = "/tmp/w20_lakehouse_parquet"
CHECKPOINT = "/tmp/w20_chk/lakehouse_sink"

COUNTRIES = ["KR", "US", "JP"]
N_PER_COUNTRY = 20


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
    producer = Producer({"bootstrap.servers": bootstrap, "acks": "all", "enable.idempotence": True})
    total = 0
    for c in COUNTRIES:
        for i in range(N_PER_COUNTRY):
            ev = {"order_id": f"{c}-{i:03d}", "user_id": f"U-{i}", "amount": 10_000 + i,
                  "country": c, "event_type": "PAYMENT",
                  "timestamp": datetime.now(timezone.utc).isoformat()}
            producer.produce(topic, value=json.dumps(ev).encode())
            total += 1
    producer.flush(15)
    print(f"  📤 시드 {total}건 방출 (country: {COUNTRIES}, 각 {N_PER_COUNTRY}건)")
    return total


def main():
    print("=" * 75)
    print("🚀 [Lakehouse Sink] 파티셔닝(country) 기반 실시간 레이크하우스 테이블 적재")
    print("=" * 75)

    # 재실행 결정성을 위해 이전 산출물 정리
    shutil.rmtree(SINK_PATH, ignore_errors=True)
    shutil.rmtree(CHECKPOINT, ignore_errors=True)

    recreate_topic(BOOTSTRAP, TOPIC)
    expected = seed(BOOTSTRAP, TOPIC)

    spark = (SparkSession.builder.appName("w20-lakehouse-sink").master("local[2]")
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

    # 파티셔닝 파케이 파일 싱크 + 체크포인트 (Exactly-once 파일 커밋)
    q = (parsed.writeStream.format("parquet")
         .option("path", SINK_PATH)
         .option("checkpointLocation", CHECKPOINT)
         .partitionBy("country")
         .trigger(availableNow=True).start())
    q.awaitTermination()

    # 검증 1: 파티션 디렉터리 존재 확인
    part_dirs = sorted(d for d in os.listdir(SINK_PATH) if d.startswith("country="))
    print(f"\n📂 생성된 파티션 디렉터리: {part_dirs}")
    assert len(part_dirs) == len(COUNTRIES), "⚠️ 파티션 개수가 기대와 다릅니다."

    # 검증 2: 적재 행 수 및 파티션별 카운트
    landed = spark.read.parquet(SINK_PATH)
    total = landed.count()
    print("📊 파티션별 적재 건수:")
    for r in landed.groupBy("country").count().orderBy("country").collect():
        print(f"  • country={r['country']}: {r['count']}건")
    print(f"📌 총 적재 행: {total}건 (기대 {expected}건)")

    assert total == expected, f"⚠️ 적재 행 수 불일치: {total} != {expected}"
    print("✅ [PASS] 파티셔닝 레이크하우스 적재 + 행 수 무결성 확인!")

    spark.stop()
    print("🎉 Level 3 - 01 실습 완료!")


if __name__ == "__main__":
    main()
