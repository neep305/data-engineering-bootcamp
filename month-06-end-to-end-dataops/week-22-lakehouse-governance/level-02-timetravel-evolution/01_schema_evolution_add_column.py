#!/usr/bin/env python3
"""
Week 22 - Level 2 - 실습 01: Delta Lake Schema Enforcement & Evolution (.option('mergeSchema', 'true'))

학습 포인트
  1) Schema Enforcement: 테이블 스키마에 없는 컬럼이 들어오면 기본적으로 쓰기가 거부된다.
  2) Schema Evolution: mergeSchema=true 로 명시하면 새 컬럼이 메타데이터에 추가되고,
     기존 Parquet 파일은 재작성되지 않는다 (과거 행은 읽을 때 null 로 채워짐).
  3) 호환되지 않는 타입 변경(double → string)은 mergeSchema 로도 허용되지 않는다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lakehouse_common import banner, fresh_table_path, get_spark, parquet_files_on_disk, read_commit  # noqa: E402


def main():
    banner("🚀 [Schema Evolution] 스키마 강제(Enforcement)와 mergeSchema 기반 컬럼 확장")
    from pyspark.sql.utils import AnalysisException

    spark = get_spark()
    path = fresh_table_path("delta_orders_schema_demo")

    spark.createDataFrame([("U1", 100.0), ("U2", 250.0)], "user_id STRING, amount DOUBLE") \
        .write.format("delta").save(path)
    print(f"📌 v0 원본 스키마: {spark.read.format('delta').load(path).schema.simpleString()}")
    files_v0 = set(parquet_files_on_disk(path))

    incoming = spark.createDataFrame([("U3", 80.0, "WELCOME10")], "user_id STRING, amount DOUBLE, discount_code STRING")
    print(f"📦 신규 유입 데이터: {incoming.schema.simpleString()} ('discount_code' 컬럼 추가됨)")

    # 1) mergeSchema 없이 Append → Schema Enforcement 로 거부
    try:
        incoming.write.format("delta").mode("append").save(path)
        raise AssertionError("스키마가 다른 Append 는 거부되어야 합니다")
    except AnalysisException as e:
        print(f"\n🚫 [Schema Enforcement] mergeSchema 없이 Append 거부: {str(e).splitlines()[0][:110]}...")

    # 2) mergeSchema=true → 컬럼 자동 확장
    incoming.write.format("delta").mode("append").option("mergeSchema", "true").save(path)
    df = spark.read.format("delta").load(path)
    print(f"\n✨ [mergeSchema=true 병합 결과]: {df.schema.simpleString()}")
    df.orderBy("user_id").show()
    meta_actions = [a for a in read_commit(path, 1) if "metaData" in a]
    print(f"🧾 v1 커밋 로그에 새 metaData(schemaString) action 기록: {len(meta_actions)}건")
    print(f"💾 v0 Parquet 파일 재작성 여부: {'없음 (기존 파일 그대로)' if files_v0 <= set(parquet_files_on_disk(path)) else '재작성됨'}")
    print("  👉 기존 v0 Parquet 파일에는 discount_code 컬럼이 없으므로 읽을 때 null 로 채워짐")

    # 3) 호환되지 않는 타입 변경은 mergeSchema 로도 거부
    bad_type = spark.createDataFrame([("U4", "N/A", None)], "user_id STRING, amount STRING, discount_code STRING")
    try:
        bad_type.write.format("delta").mode("append").option("mergeSchema", "true").save(path)
        raise AssertionError("double → string 타입 변경은 거부되어야 합니다")
    except AnalysisException as e:
        print(f"\n🚫 [Type Safety] amount double → string 변경 거부: {str(e).splitlines()[0][:110]}...")

    # 자가 검증
    rows = {r.user_id: r.discount_code for r in df.collect()}
    assert rows == {"U1": None, "U2": None, "U3": "WELCOME10"}
    assert len(meta_actions) == 1 and files_v0 <= set(parquet_files_on_disk(path))
    assert spark.read.format("delta").load(path).count() == 3, "거부된 쓰기는 반영되면 안 됩니다"
    print("\n🎉 Level 2 - 01 실습 완료!")


if __name__ == "__main__":
    main()
