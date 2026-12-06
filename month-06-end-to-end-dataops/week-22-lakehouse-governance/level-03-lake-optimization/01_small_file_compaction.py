#!/usr/bin/env python3
"""
Week 22 - Level 3 - 실습 01: Delta Lake File Compaction (OPTIMIZE) — 실제 Delta Lake

학습 포인트
  1) 마이크로배치(스트리밍) 인제스천은 커밋마다 작은 파일을 만든다 → Small File Problem.
  2) OPTIMIZE 는 작은 파일들을 큰 파일로 다시 써서 'remove N개 + add M개'를 하나의 커밋으로 원자적으로 기록한다.
     (dataChange=false 이므로 데이터 내용은 그대로, 스트리밍 소비자도 중복 처리하지 않는다)
  3) 교체된 작은 파일은 VACUUM 전까지 디스크에 남는다 (타임 트래블용).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lakehouse_common import (  # noqa: E402
    active_files, banner, commit_versions, fresh_table_path, get_spark, parquet_files_on_disk, read_commit,
)

NUM_MICRO_BATCHES = 30


def main():
    banner("🚀 [File Compaction] 마이크로배치 소형 파일 병합 (OPTIMIZE)")
    from pyspark.sql import functions as F

    spark = get_spark()
    path = fresh_table_path("delta_sales_streaming")
    t = f"delta.`{path}`"

    # 스트리밍 인제스천 흉내: 30번의 작은 Append 커밋 (각 배치 2개 파일)
    for batch_id in range(NUM_MICRO_BATCHES):
        spark.range(batch_id * 100, (batch_id + 1) * 100) \
            .withColumn("amount", (F.col("id") % 97) * 1.5) \
            .withColumn("batch_id", F.lit(batch_id)) \
            .repartition(2).write.format("delta").mode("append").save(path)

    detail = spark.sql(f"DESCRIBE DETAIL {t}").collect()[0]
    print(f"📦 Compaction 전: {detail['numFiles']}개 파일, 평균 {detail['sizeInBytes'] / detail['numFiles'] / 1024:.1f} KB "
          f"(커밋 {len(commit_versions(path))}개)")
    print("  🚨 문제점: 파일당 open/GET 오버헤드, 드라이버 메타데이터(로그) 부하, 작은 row group 으로 압축·스캔 효율 저하")
    sum_before = spark.sql(f"SELECT SUM(amount), COUNT(*) FROM {t}").collect()[0]

    print("\n✨ OPTIMIZE 실행 결과 (operation metrics):")
    metrics = spark.sql(f"OPTIMIZE {t}").select("metrics.numFilesRemoved", "metrics.numFilesAdded").collect()[0]
    print(f"  • numFilesRemoved={metrics['numFilesRemoved']} ➔ numFilesAdded={metrics['numFilesAdded']}")

    detail_after = spark.sql(f"DESCRIBE DETAIL {t}").collect()[0]
    sum_after = spark.sql(f"SELECT SUM(amount), COUNT(*) FROM {t}").collect()[0]
    last = max(commit_versions(path))
    kinds = [next(iter(a)) for a in read_commit(path, last)]
    print(f"📦 Compaction 후: {detail_after['numFiles']}개 파일 ({detail_after['sizeInBytes'] / 1024:.1f} KB)")
    print(f"🧾 v{last} 커밋 로그: remove {kinds.count('remove')}개 + add {kinds.count('add')}개 를 하나의 커밋으로 기록")
    print(f"💾 디스크에는 여전히 {len(parquet_files_on_disk(path))}개 Parquet 파일 존재 → VACUUM 으로 정리")
    print("  ⚡ 실제 운영에서는 target 파일 크기(기본 1GB, spark.databricks.delta.optimize.maxFileSize)로 병합합니다.")

    # 자가 검증
    assert detail["numFiles"] == NUM_MICRO_BATCHES * 2
    assert detail_after["numFiles"] < detail["numFiles"] and len(active_files(path)) == detail_after["numFiles"]
    assert tuple(sum_before) == tuple(sum_after), "OPTIMIZE 는 데이터 내용을 바꾸면 안 됩니다"
    assert kinds.count("remove") == metrics["numFilesRemoved"]
    print("\n🎉 Level 3 - 01 실습 완료!")


if __name__ == "__main__":
    main()
