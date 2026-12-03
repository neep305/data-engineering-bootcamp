#!/usr/bin/env python3
"""Week 19 - Level 3 - 실습 01: 시간 범위 제약(Time Range) 기반 스트림-스트림 조인"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _common import build_spark, fresh_dir, clean_dir, seed_topic, KAFKA_BOOTSTRAP

from pyspark.sql.functions import col, from_json, expr
from pyspark.sql.types import StructType, StructField, StringType

IMP_TOPIC = "w19.impressions"
CLK_TOPIC = "w19.clicks"
CHK = "/tmp/w19_chk_l3_01"

SCHEMA = StructType([
    StructField("imp_id", StringType()),
    StructField("ts", StringType()),
])


def kafka_stream(spark, topic, id_alias, ts_alias):
    return (
        spark.readStream.format("kafka")
        .option("kafka.bootstrap.servers", KAFKA_BOOTSTRAP)
        .option("subscribe", topic)
        .option("startingOffsets", "earliest")
        .load()
        .selectExpr("CAST(value AS STRING) AS json_str")
        .select(from_json(col("json_str"), SCHEMA).alias("e"))
        .select(col("e.imp_id").alias(id_alias), col("e.ts").cast("timestamp").alias(ts_alias))
    )


def main():
    print("=" * 75)
    print("🚀 [Stream-Stream Join] 노출(impression)-클릭(click) 시간범위 조인 (REAL pyspark)")
    print("=" * 75)

    # 노출: A,B 모두 10:00
    impressions = [
        {"imp_id": "A", "ts": "2026-08-30 10:00:00"},
        {"imp_id": "B", "ts": "2026-08-30 10:00:00"},
    ]
    # 클릭: A@10:05(노출 후 5분 -> 매칭), A@10:20(20분 -> 범위밖), B@10:30(30분 -> 범위밖)
    clicks = [
        {"imp_id": "A", "ts": "2026-08-30 10:05:00"},
        {"imp_id": "A", "ts": "2026-08-30 10:20:00"},
        {"imp_id": "B", "ts": "2026-08-30 10:30:00"},
    ]
    seed_topic(IMP_TOPIC, impressions, key_field="imp_id")
    seed_topic(CLK_TOPIC, clicks, key_field="imp_id")

    spark = build_spark("w19-l3-01-join")
    fresh_dir(CHK)

    imp = kafka_stream(spark, IMP_TOPIC, "imp_id", "imp_ts").withWatermark("imp_ts", "30 minutes")
    clk = kafka_stream(spark, CLK_TOPIC, "click_imp_id", "click_ts").withWatermark("click_ts", "30 minutes")

    print("📌 양쪽 스트림 모두 withWatermark 필수 → 조인 상태(State)가 무한 증식하지 않고 만료 정리됨.")
    print("💡 시간 범위 제약: 노출 후 10분 이내의 클릭만 매칭 (click_ts BETWEEN imp_ts AND imp_ts + 10 min).")

    joined = imp.join(
        clk,
        expr(
            """
            imp_id = click_imp_id AND
            click_ts >= imp_ts AND
            click_ts <= imp_ts + interval 10 minutes
            """
        ),
        "inner",
    ).select("imp_id", "imp_ts", "click_ts")

    q = (
        joined.writeStream.format("memory")
        .queryName("joined")
        .outputMode("append")
        .option("checkpointLocation", CHK)
        .trigger(availableNow=True)
        .start()
    )
    q.awaitTermination()

    res = spark.sql(
        "SELECT imp_id, date_format(imp_ts,'HH:mm') imp, date_format(click_ts,'HH:mm') clk "
        "FROM joined ORDER BY imp_id, click_ts"
    )
    res.show(truncate=False)
    pairs = [(r["imp_id"], r["clk"]) for r in res.collect()]

    # 기대: A 노출 -> A 클릭(10:05) 1건만 매칭. 범위밖 A(10:20)/B(10:30)는 미매칭.
    assert pairs == [("A", "10:05")], f"스트림-스트림 조인 결과 오류: {pairs}"
    print(f"✅ 매칭 결과 {pairs} → 10분 범위내 클릭만 매칭, 범위밖(A@10:20, B@10:30)은 제외 확인")

    spark.stop()
    clean_dir(CHK)
    print("\n🎉 Level 3 - 01 실습 완료!")


if __name__ == "__main__":
    main()
