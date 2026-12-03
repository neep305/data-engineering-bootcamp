#!/usr/bin/env python3
"""
Week 13 - Level 4 - 실습 02: Driver OOM 실측 & collect() 회피 (실제 PySpark)

spark.driver.maxResultSize 를 작게 설정한 뒤, 대용량 df.collect() 가 실제로 Driver
OOM(결과 크기 초과) 예외를 던지는 것을 유발/포착하고, 안전한 대안(count / take /
write.partitionBy)이 정상 동작함을 검증합니다.
"""
import shutil
import tempfile

from pyspark.sql import SparkSession
from pyspark.sql import functions as F


def build_spark(app_name: str) -> SparkSession:
    spark = (
        SparkSession.builder
        .master("local[*]")
        .appName(app_name)
        .config("spark.ui.enabled", "false")
        # 일부러 결과 크기 상한을 1MB로 낮춰 Driver OOM을 재현
        .config("spark.driver.maxResultSize", "1m")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")
    return spark


def main():
    print("=" * 75)
    print("🩺 [Driver OOM 실측] 대용량 collect()의 위험을 실제로 유발/포착")
    print("=" * 75)

    spark = build_spark("week13-l4-oom")

    # 약 200만 건 → collect 시 1MB 결과 상한을 훌쩍 초과
    big_df = spark.range(0, 2_000_000).withColumn("v", F.col("id") * 2)
    print(f"📦 데이터 규모: {big_df.count():,} rows (maxResultSize=1m 설정)")

    print("\n🚨 [Anti-pattern] 전체를 드라이버로 가져오는 big_df.collect() 시도...")
    oom_triggered = False
    try:
        big_df.collect()
    except Exception as e:  # Py4JJavaError 등
        msg = str(e)
        oom_triggered = "maxResultSize" in msg or "bigger than" in msg
        first_line = msg.strip().splitlines()[0]
        print(f"  💥 예외 발생(예상된 동작): {first_line}")
        print("  👉 원인: 분산 결과 전체를 단일 드라이버 JVM 힙으로 수집 → OOM/한도 초과")

    print("\n✅ [Best-practice] 드라이버 메모리를 지키는 안전한 대안들:")
    # 1) count: 분산 집계, 드라이버에는 숫자 1개만
    total = big_df.count()
    print(f"  • df.count()            → 분산 집계 결과(스칼라)만 수신: {total:,}")
    # 2) take: 상위 N행만
    sample = big_df.take(3)
    print(f"  • df.take(3)            → 상위 3행만 수신: {[r['v'] for r in sample]}")
    # 3) write.partitionBy: 익스큐터가 분산 파일로 직접 저장
    out_dir = tempfile.mkdtemp(prefix="spark_oom_safe_")
    (
        big_df.withColumn("bucket", F.col("id") % 4)
        .write.mode("overwrite")
        .partitionBy("bucket")
        .parquet(out_dir)
    )
    written = spark.read.parquet(out_dir).count()
    print(f"  • df.write.partitionBy() → 분산 파일로 저장 후 재검증 count: {written:,}")

    assert oom_triggered, "대용량 collect()가 maxResultSize 초과를 유발해야 합니다"
    assert total == 2_000_000, "count 결과 불일치"
    assert written == total, "저장/재로딩 후 행수 불일치"
    print("\n✅ [Assert] collect() OOM 유발 + 안전 대안(count/take/write) 정상 동작 확인.")

    shutil.rmtree(out_dir, ignore_errors=True)
    print("\n🎉 Level 4 - 02 실습 완료!")


if __name__ == "__main__":
    main()
