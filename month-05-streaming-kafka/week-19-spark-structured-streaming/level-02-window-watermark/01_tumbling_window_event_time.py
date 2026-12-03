#!/usr/bin/env python3
"""Week 19 - Level 2 - 실습 01: 5분 고정 텀블링 윈도우 실시간 집계"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _common import build_spark, fresh_dir, clean_dir, seed_topic, KAFKA_BOOTSTRAP

from pyspark.sql.functions import col, from_json, window
from pyspark.sql.types import StructType, StructField, StringType, LongType

TOPIC = "w19.window"
CHK = "/tmp/w19_chk_l2_01"


def main():
    print("=" * 75)
    print("🚀 [Tumbling Window] event-time 기준 5분 고정 윈도우 집계 (REAL pyspark)")
    print("=" * 75)

    # 이벤트 시간(ts)을 JSON 필드로 실어 시딩. 3개의 5분 윈도우에 걸쳐 분포.
    #   W1 [10:00,10:05): 3건 / W2 [10:05,10:10): 2건 / W3 [10:10,10:15): 1건
    events = [
        {"user": "U1", "ts": "2026-08-30 10:01:20"},
        {"user": "U2", "ts": "2026-08-30 10:02:00"},
        {"user": "U3", "ts": "2026-08-30 10:04:15"},
        {"user": "U4", "ts": "2026-08-30 10:06:50"},
        {"user": "U5", "ts": "2026-08-30 10:09:59"},
        {"user": "U6", "ts": "2026-08-30 10:12:10"},
    ]
    seed_topic(TOPIC, events, key_field="user")

    spark = build_spark("w19-l2-01-tumbling")
    fresh_dir(CHK)

    schema = StructType([
        StructField("user", StringType()),
        StructField("ts", StringType()),
    ])

    parsed = (
        spark.readStream.format("kafka")
        .option("kafka.bootstrap.servers", KAFKA_BOOTSTRAP)
        .option("subscribe", TOPIC)
        .option("startingOffsets", "earliest")
        .load()
        .selectExpr("CAST(value AS STRING) AS json_str")
        .select(from_json(col("json_str"), schema).alias("e"))
        .select(col("e.user").alias("user"), col("e.ts").cast("timestamp").alias("ts"))
    )

    print("📌 window(col('ts'), '5 minutes') 로 event-time 을 5분 버킷으로 그룹핑합니다.")
    agg = parsed.groupBy(window(col("ts"), "5 minutes")).count()

    q = (
        agg.writeStream.format("memory")
        .queryName("win_counts")
        .outputMode("complete")
        .option("checkpointLocation", CHK)
        .trigger(availableNow=True)
        .start()
    )
    q.awaitTermination()

    res = spark.sql(
        "SELECT date_format(window.start,'HH:mm') AS w_start, count "
        "FROM win_counts ORDER BY window.start"
    )
    res.show(truncate=False)
    got = {r["w_start"]: r["count"] for r in res.collect()}
    expected = {"10:00": 3, "10:05": 2, "10:10": 1}
    print(f"✅ 윈도우별 집계 {got} == 기대 분포 {expected}")
    assert got == expected, f"텀블링 윈도우 집계 오류: {got}"

    spark.stop()
    clean_dir(CHK)
    print("\n🎉 Level 2 - 01 실습 완료!")


if __name__ == "__main__":
    main()
