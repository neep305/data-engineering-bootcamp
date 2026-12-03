#!/usr/bin/env python3
"""Week 19 - Level 1 - 실습 01: spark.readStream 및 마이크로 배치 흐름"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _common import build_spark, fresh_dir, clean_dir, seed_topic, KAFKA_BOOTSTRAP

from pyspark.sql.functions import col, from_json
from pyspark.sql.types import StructType, StructField, StringType, LongType

TOPIC = "w19.basic"
CHK = "/tmp/w19_chk_l1_01"


def main():
    print("=" * 75)
    print("🚀 [Structured Streaming] spark.readStream & 마이크로 배치 (REAL Kafka + pyspark)")
    print("=" * 75)

    # 1) confluent-kafka 프로듀서로 고정된 이벤트를 먼저 Kafka 에 시딩
    events = [
        {"user_id": "U1", "action": "CLICK", "amount": 0},
        {"user_id": "U2", "action": "PURCHASE", "amount": 50000},
        {"user_id": "U3", "action": "CLICK", "amount": 0},
        {"user_id": "U1", "action": "PURCHASE", "amount": 80000},
        {"user_id": "U4", "action": "VIEW", "amount": 0},
    ]
    seed_topic(TOPIC, events, key_field="user_id")
    expected = len(events)

    spark = build_spark("w19-l1-01-readstream")
    fresh_dir(CHK)

    print("📌 spark.readStream.format('kafka') 로 무한 스트림 소스를 '정의'만 합니다 (지연 실행).")
    schema = StructType([
        StructField("user_id", StringType()),
        StructField("action", StringType()),
        StructField("amount", LongType()),
    ])

    stream = (
        spark.readStream.format("kafka")
        .option("kafka.bootstrap.servers", KAFKA_BOOTSTRAP)
        .option("subscribe", TOPIC)
        .option("startingOffsets", "earliest")
        .load()
        # Kafka 의 value(binary) -> STRING -> from_json 으로 구조화
        .selectExpr("CAST(value AS STRING) AS json_str")
        .select(from_json(col("json_str"), schema).alias("e"))
        .select("e.*")
    )

    print("💡 마이크로 배치 모델: 엔진은 스트림을 작은 배치 단위로 잘라 반복 처리합니다.")
    print("💡 trigger(availableNow=True): 현재 가용 데이터를 모두 처리한 뒤 스스로 종료 (검증용 bounded 실행).")

    query = (
        stream.writeStream.format("memory")
        .queryName("basic_events")
        .outputMode("append")
        .option("checkpointLocation", CHK)
        .trigger(availableNow=True)
        .start()
    )
    query.awaitTermination()

    # 2) 마이크로 배치 진행 상황(lastProgress) 관찰
    last = query.lastProgress
    if last:
        print(f"⚙️  lastProgress batchId={last.get('batchId')} "
              f"numInputRows={last.get('numInputRows')} sink={last.get('sink', {}).get('description', 'memory')}")

    # 3) 인메모리 테이블을 쿼리하여 실제 결과 행 검증
    result = spark.sql("SELECT * FROM basic_events")
    got = result.count()
    result.show(truncate=False)
    print(f"✅ 시딩 {expected}건 == 스트리밍 수신 {got}건")
    assert got == expected, f"수신 행 수 불일치: expected={expected} got={got}"

    purchase = spark.sql("SELECT COUNT(*) c FROM basic_events WHERE action='PURCHASE'").collect()[0]["c"]
    assert purchase == 2, f"PURCHASE 집계 오류: {purchase}"
    print(f"✅ from_json 파싱 검증: PURCHASE 이벤트 {purchase}건")

    spark.stop()
    clean_dir(CHK)
    print("\n🎉 Level 1 - 01 실습 완료!")


if __name__ == "__main__":
    main()
