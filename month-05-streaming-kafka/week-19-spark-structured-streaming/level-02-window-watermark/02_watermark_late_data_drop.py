#!/usr/bin/env python3
"""Week 19 - Level 2 - 실습 02: withWatermark()를 통한 지연 데이터 폐기 & OOM 방지"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _common import build_spark, fresh_dir, clean_dir, seed_topic, produce_json, KAFKA_BOOTSTRAP

from pyspark.sql.functions import col, from_json, window
from pyspark.sql.types import StructType, StructField, StringType

TOPIC = "w19.late"
CHK = "/tmp/w19_chk_l2_02"

SCHEMA = StructType([
    StructField("id", StringType()),
    StructField("ts", StringType()),
])


def build_windowed_agg(spark):
    parsed = (
        spark.readStream.format("kafka")
        .option("kafka.bootstrap.servers", KAFKA_BOOTSTRAP)
        .option("subscribe", TOPIC)
        .option("startingOffsets", "earliest")
        .load()
        .selectExpr("CAST(value AS STRING) AS json_str")
        .select(from_json(col("json_str"), SCHEMA).alias("e"))
        .select(col("e.id").alias("id"), col("e.ts").cast("timestamp").alias("ts"))
    )
    # 워터마크 = 관측된 최대 이벤트시간 - 10분. 이보다 오래된 이벤트는 폐기 대상.
    return (
        parsed.withWatermark("ts", "10 minutes")
        .groupBy(window(col("ts"), "5 minutes"))
        .count()
    )


# append 모드로 확정 방출된 (윈도우 시작, count) 를 두 실행에 걸쳐 수집
EMITTED = []


def _collect(batch_df, batch_id):
    from pyspark.sql.functions import date_format
    for r in batch_df.select(
        date_format("window.start", "HH:mm").alias("w_start"), "count"
    ).collect():
        EMITTED.append((r["w_start"], r["count"]))


def run_batch(spark):
    # 메모리 싱크는 체크포인트 복구를 지원하지 않으므로 foreachBatch 사용(복구 가능 + 결과 수집)
    q = (
        build_windowed_agg(spark)
        .writeStream.foreachBatch(_collect)
        .outputMode("append")
        .option("checkpointLocation", CHK)  # 두 실행이 동일 체크포인트를 공유 -> 워터마크 복원
        .trigger(availableNow=True)
        .start()
    )
    q.awaitTermination()
    return q


def main():
    print("=" * 75)
    print("🚀 [Watermark] withWatermark('ts','10 minutes') 지연 데이터 폐기 (REAL pyspark)")
    print("=" * 75)

    # 1) 정상(on-time) 이벤트 시딩. E3(10:30)이 워터마크를 10:20 까지 전진시키고 체크포인트에 저장됨.
    on_time = [
        {"id": "E1", "ts": "2026-08-30 10:01:00"},  # W1 [10:00,10:05)
        {"id": "E2", "ts": "2026-08-30 10:02:00"},  # W1
        {"id": "E3", "ts": "2026-08-30 10:30:00"},  # 워터마크 전진 -> 10:20
    ]
    seed_topic(TOPIC, on_time, key_field="id")

    spark = build_spark("w19-l2-02-watermark")
    fresh_dir(CHK)

    print("\n📌 [1차 실행] 정상 이벤트 처리 -> 워터마크(10:20)를 체크포인트에 커밋")
    run_batch(spark)
    print("   (append 모드: 워터마크가 W1 종료(10:05)를 지났으므로 W1 확정 방출)")

    # 2) 극단적으로 지연된 이벤트(10:03)를 '뒤늦게' 같은 토픽에 추가로 도착시킴
    print("\n📌 [지연 도착] LATE(10:03) 이벤트를 뒤늦게 Kafka 에 추가 (워터마크 10:20 보다 과거)")
    produce_json(TOPIC, [{"id": "LATE", "ts": "2026-08-30 10:03:00"}], key_field="id")

    print("\n📌 [2차 실행] 동일 체크포인트로 재개 -> 복원된 워터마크(10:20)로 LATE 판정")
    print("💡 10:03 < 워터마크 10:20 이므로 LATE 는 상태에 반영되지 않고 즉시 폐기됩니다 (State purge / OOM 방지).")
    run_batch(spark)

    # 두 실행에 걸쳐 확정 방출된 (윈도우, count) 를 합산
    rows = {}
    for w_start, cnt in EMITTED:
        rows[w_start] = cnt
    print(f"📊 확정 방출된 윈도우 집계: {rows}")

    # W1 은 정상 2건(E1,E2)만 확정 집계. 지연된 LATE(10:03)가 폐기되었으므로 3이 아님.
    assert rows.get("10:00") == 2, f"W1 이 2가 아님(지연 데이터가 잘못 반영됨?): {rows}"
    assert 3 not in rows.values(), f"count=3 인 윈도우가 있으면 안 됨(지연 미폐기): {rows}"
    print(f"✅ W1(10:00) count == 2  → 지연 이벤트 LATE(10:03) 는 워터마크 초과로 폐기(DROPPED) 확인")

    spark.stop()
    clean_dir(CHK)
    print("\n🎉 Level 2 - 02 실습 완료!")


if __name__ == "__main__":
    main()
