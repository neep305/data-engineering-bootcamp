#!/usr/bin/env python3
"""Week 19 - Level 3 - 실습 02: RocksDB State Store를 통한 무제한 상태 관리"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _common import build_spark, fresh_dir, clean_dir, seed_topic, KAFKA_BOOTSTRAP

from pyspark.sql.functions import col, from_json
from pyspark.sql.types import StructType, StructField, StringType

TOPIC = "w19.state"
CHK = "/tmp/w19_chk_l3_02"
ROCKSDB_PROVIDER = "org.apache.spark.sql.execution.streaming.state.RocksDBStateStoreProvider"


def main():
    print("=" * 75)
    print("🚀 [RocksDB State Store] Off-Heap 기반 무제한 상태 관리 (REAL pyspark)")
    print("=" * 75)

    events = [
        {"user": "U1"}, {"user": "U1"}, {"user": "U1"},
        {"user": "U2"}, {"user": "U2"},
        {"user": "U3"},
    ]
    seed_topic(TOPIC, events, key_field="user")

    # RocksDBStateStoreProvider 를 활성화한 세션 (기본값은 HDFSBackedStateStoreProvider)
    spark = build_spark(
        "w19-l3-02-rocksdb",
        extra_conf={"spark.sql.streaming.stateStore.providerClass": ROCKSDB_PROVIDER},
    )
    fresh_dir(CHK)

    active = spark.conf.get("spark.sql.streaming.stateStore.providerClass")
    print(f"📦 활성 State Store Provider: {active}")
    print("💡 기본 HDFSBackedStateStoreProvider: 상태를 JVM 힙에 유지 → 수백만 키에서 GC Stop-the-world/OOM 위험.")
    print("💡 RocksDBStateStoreProvider: C++ 임베디드 KV 엔진(Off-Heap 디스크) → JVM 힙 부담 없이 대규모 상태 관리.")
    assert active == ROCKSDB_PROVIDER, "RocksDB State Store 가 활성화되지 않음"

    schema = StructType([StructField("user", StringType())])
    parsed = (
        spark.readStream.format("kafka")
        .option("kafka.bootstrap.servers", KAFKA_BOOTSTRAP)
        .option("subscribe", TOPIC)
        .option("startingOffsets", "earliest")
        .load()
        .selectExpr("CAST(value AS STRING) AS json_str")
        .select(from_json(col("json_str"), schema).alias("e"))
        .select("e.user")
    )

    # 상태 기반 집계: 유저별 러닝 카운트 (상태가 State Store 에 유지됨)
    agg = parsed.groupBy("user").count()

    q = (
        agg.writeStream.format("memory")
        .queryName("state_counts")
        .outputMode("complete")
        .option("checkpointLocation", CHK)
        .trigger(availableNow=True)
        .start()
    )
    q.awaitTermination()

    res = spark.sql("SELECT user, count FROM state_counts ORDER BY user")
    res.show(truncate=False)
    got = {r["user"]: r["count"] for r in res.collect()}
    expected = {"U1": 3, "U2": 2, "U3": 1}
    print(f"✅ RocksDB 상태 기반 집계 {got} == 기대값 {expected}")
    assert got == expected, f"상태 집계 오류: {got}"

    # 체크포인트 하위에 RocksDB 상태 디렉터리가 생성되었는지 확인
    state_dir = os.path.join(CHK, "state")
    assert os.path.isdir(state_dir), "state 디렉터리 미생성"
    print(f"✅ 상태 저장소 디렉터리 생성 확인: {state_dir}")

    spark.stop()
    clean_dir(CHK)
    print("\n🎉 Level 3 - 02 실습 완료!")


if __name__ == "__main__":
    main()
