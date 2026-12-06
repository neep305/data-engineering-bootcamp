#!/usr/bin/env python3
"""
Week 22 - Level 1 - 실습 02: 실제 _delta_log 커밋 로그 해부 & 로그 리플레이(Log Replay)

학습 포인트
  1) 커밋마다 _delta_log/0000...N.json 파일 1개가 생성되고, 각 줄은 하나의 action
     (commitInfo / protocol / metaData / add / remove) 이다.
  2) add action 의 stats(numRecords, minValues, maxValues, nullCount)가 파일 스킵(Data Skipping)의 근거다.
  3) DELETE 는 기존 파일을 지우지 않는다: 기존 파일에 remove, 남길 행을 다시 쓴 새 파일에 add 를 기록한다.
  4) '현재 테이블' = 0번 커밋부터 add/remove 를 순서대로 적용(리플레이)한 결과.
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lakehouse_common import (  # noqa: E402
    active_files, banner, commit_versions, fresh_table_path, get_spark, parquet_files_on_disk, read_commit,
)


def summarize_action(action: dict) -> str:
    kind = next(iter(action))
    body = action[kind]
    if kind == "commitInfo":
        return f"commitInfo  operation={body['operation']} params={body.get('operationParameters')}"
    if kind == "protocol":
        return f"protocol    minReader={body['minReaderVersion']} minWriter={body['minWriterVersion']}"
    if kind == "metaData":
        fields = [f["name"] + ":" + f["type"] for f in json.loads(body["schemaString"])["fields"]]
        return f"metaData    schema={fields} partitionColumns={body['partitionColumns']}"
    if kind == "add":
        stats = json.loads(body["stats"])
        return (f"add         {body['path']}\n"
                f"              └ numRecords={stats['numRecords']} min={stats['minValues']} max={stats['maxValues']}")
    if kind == "remove":
        return f"remove      {body['path']} (dataChange={body.get('dataChange')})"
    return f"{kind:<11} {body}"


def main():
    banner("🚀 [Delta Log 해부] _delta_log/*.json 커밋 로그 실제 구조와 로그 리플레이")
    spark = get_spark()
    path = fresh_table_path("delta_sales_log_demo")

    # v0: 파티션(dt) 테이블 생성, v1: 다른 날짜 Append, v2: 금액 0 이하 행 DELETE
    spark.createDataFrame(
        [("U1", 120.0, "2026-08-30"), ("U2", -5.0, "2026-08-30"), ("U3", 4500.0, "2026-08-30")],
        "user_id STRING, amount DOUBLE, dt STRING",
    ).coalesce(1).write.format("delta").partitionBy("dt").save(path)
    spark.createDataFrame([("U4", 80.0, "2026-08-31")], "user_id STRING, amount DOUBLE, dt STRING") \
        .write.format("delta").mode("append").save(path)
    spark.sql(f"DELETE FROM delta.`{path}` WHERE amount <= 0")

    for v in commit_versions(path):
        print(f"\n📄 _delta_log/{v:020d}.json")
        for action in read_commit(path, v):
            print("   • " + summarize_action(action))

    print("\n" + "-" * 75)
    print("🧾 DESCRIBE HISTORY (엔진이 같은 로그를 읽어 보여주는 커밋 이력)")
    spark.sql(f"DESCRIBE HISTORY delta.`{path}`") \
        .select("version", "operation", "operationMetrics.numRemovedFiles", "operationMetrics.numAddedFiles") \
        .orderBy("version").show(truncate=False)

    live = active_files(path)
    on_disk = parquet_files_on_disk(path)
    print("🔁 로그 리플레이 결과 (현재 버전에서 유효한 파일):")
    for f, stats in sorted(live.items()):
        print(f"   ✅ {f}  rows={stats['numRecords']}")
    print(f"💾 디스크의 Parquet 파일 {len(on_disk)}개 중 {len(live)}개만 유효 → 나머지는 remove 된 과거 버전 파일 (타임 트래블용)")

    # 자가 검증
    assert commit_versions(path) == [0, 1, 2]
    v2_kinds = [next(iter(a)) for a in read_commit(path, 2)]
    assert "remove" in v2_kinds and "add" in v2_kinds, "DELETE 는 remove + add(재작성) 로 기록되어야 합니다"
    assert sum(s["numRecords"] for s in live.values()) == spark.read.format("delta").load(path).count() == 3
    assert len(on_disk) > len(live), "remove 된 파일은 VACUUM 전까지 디스크에 남아 있어야 합니다"

    print("\n💡 Delta Lake / Iceberg의 핵심:")
    print("  1. 물리 파일 목록(add/remove)과 파일별 통계(min/max/nulls)가 로그에 불변(immutable)으로 기록됨")
    print("  2. 엔진은 스토리지 LIST 없이 로그만 리플레이해 현재 파일 목록을 얻고, 통계로 파일을 프루닝함")
    print("\n🎉 Level 1 - 02 실습 완료!")


if __name__ == "__main__":
    main()
