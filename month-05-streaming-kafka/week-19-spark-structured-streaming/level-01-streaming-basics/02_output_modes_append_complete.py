#!/usr/bin/env python3
"""Week 19 - Level 1 - 실습 02: Append vs Complete vs Update 3대 출력 모드"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _common import build_spark, fresh_dir, clean_dir, seed_topic, KAFKA_BOOTSTRAP

from pyspark.sql.functions import col, from_json
from pyspark.sql.types import StructType, StructField, StringType, LongType

TOPIC = "w19.orders"


def _parsed_stream(spark):
    schema = StructType([
        StructField("order_id", StringType()),
        StructField("category", StringType()),
        StructField("amount", LongType()),
    ])
    return (
        spark.readStream.format("kafka")
        .option("kafka.bootstrap.servers", KAFKA_BOOTSTRAP)
        .option("subscribe", TOPIC)
        .option("startingOffsets", "earliest")
        .load()
        .selectExpr("CAST(value AS STRING) AS json_str")
        .select(from_json(col("json_str"), schema).alias("o"))
        .select("o.*")
    )


def run_query(spark, df, mode, name, chk):
    fresh_dir(chk)
    q = (
        df.writeStream.format("memory")
        .queryName(name)
        .outputMode(mode)
        .option("checkpointLocation", chk)
        .trigger(availableNow=True)
        .start()
    )
    q.awaitTermination()
    clean_dir(chk)
    return spark.sql(f"SELECT * FROM {name}")


def main():
    print("=" * 75)
    print("🚀 [Output Modes] Append vs Complete vs Update (REAL pyspark)")
    print("=" * 75)

    events = [
        {"order_id": "O1", "category": "BOOK", "amount": 10000},
        {"order_id": "O2", "category": "BOOK", "amount": 12000},
        {"order_id": "O3", "category": "FOOD", "amount": 8000},
        {"order_id": "O4", "category": "FOOD", "amount": 9000},
        {"order_id": "O5", "category": "FOOD", "amount": 7000},
        {"order_id": "O6", "category": "TECH", "amount": 300000},
    ]
    seed_topic(TOPIC, events, key_field="order_id")

    spark = build_spark("w19-l1-02-outputmodes")

    # 1) Complete 모드: 집계 결과 '전체 테이블'을 매 배치마다 다시 방출
    print("\n📌 [Complete] groupBy(category).count() → 매 배치 전체 집계 테이블을 재방출")
    print("💡 집계 쿼리는 워터마크 없이도 Complete 모드로 전체 결과를 계속 갱신할 수 있습니다.")
    agg = _parsed_stream(spark).groupBy("category").count()
    agg_res = run_query(spark, agg, "complete", "agg_complete", "/tmp/w19_chk_l1_02_c")
    counts = {r["category"]: r["count"] for r in agg_res.collect()}
    agg_res.orderBy("category").show(truncate=False)
    expected_counts = {"BOOK": 2, "FOOD": 3, "TECH": 1}
    print(f"✅ Complete 집계 결과 {counts} == 기대값 {expected_counts}")
    assert counts == expected_counts, f"Complete 집계 오류: {counts}"

    # 2) Update 모드: 이번 배치에서 '변경된' 그룹만 방출 (RDBMS UPSERT 연동 최적)
    print("\n📌 [Update] 변경/신규 집계 행만 방출 → 결과 정확성은 Complete 와 동일")
    agg2 = _parsed_stream(spark).groupBy("category").count()
    upd_res = run_query(spark, agg2, "update", "agg_update", "/tmp/w19_chk_l1_02_u")
    upd_counts = {r["category"]: r["count"] for r in upd_res.collect()}
    assert upd_counts == expected_counts, f"Update 집계 오류: {upd_counts}"
    print(f"✅ Update 결과 {upd_counts} == 기대값 {expected_counts}")

    # 3) Append 모드: 비집계 projection/filter → 확정된 새 행만 추가
    print("\n📌 [Append] 비집계 필터(amount>=10000) → 새 행만 싱크에 추가")
    print("💡 워터마크 없는 집계에는 Append 불가: 어떤 행이 '최종 확정'인지 알 수 없기 때문입니다.")
    proj = _parsed_stream(spark).where(col("amount") >= 10000).select("order_id", "amount")
    app_res = run_query(spark, proj, "append", "proj_append", "/tmp/w19_chk_l1_02_a")
    ids = sorted(r["order_id"] for r in app_res.collect())
    app_res.orderBy("order_id").show(truncate=False)
    assert ids == ["O1", "O2", "O6"], f"Append projection 오류: {ids}"
    print(f"✅ Append 결과 {ids} (amount>=10000 인 3건만 통과)")

    spark.stop()
    print("\n🎉 Level 1 - 02 실습 완료!")


if __name__ == "__main__":
    main()
