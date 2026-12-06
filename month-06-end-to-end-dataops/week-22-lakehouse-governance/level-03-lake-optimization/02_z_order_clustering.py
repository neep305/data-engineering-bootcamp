#!/usr/bin/env python3
"""
Week 22 - Level 3 - 실습 02: Z-Order 다차원 클러스터링 기반 Data Skipping — 실제 Delta Lake

같은 데이터를 세 가지 레이아웃으로 저장하고, 필터 조건별로 '읽어야 하는 파일 수'를 비교합니다.
  A) 무작위 배치         : 모든 파일의 min/max 범위가 넓어 거의 스킵 불가
  B) ORDER BY (user_id, event_date) 선형 정렬 : user_id 필터는 잘 스킵, event_date 필터는 스킵 효과 미미
  C) OPTIMIZE ZORDER BY (user_id, event_date) : 두 컬럼 모두에 대해 고르게 스킵

스킵 판정은 실제 엔진과 동일하게 _delta_log 의 add.stats(minValues/maxValues)로 계산합니다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lakehouse_common import active_files, banner, fresh_table_path, get_spark  # noqa: E402

NUM_ROWS = 200_000
NUM_FILES = 16
TARGET_USER = 4242
TARGET_DAY = 123  # event_day (0~364)


def files_to_scan(path, column, value):
    """min <= value <= max 인 파일만 읽으면 된다 (나머지는 Data Skipping)."""
    files = active_files(path)
    hit = sum(1 for s in files.values() if s["minValues"][column] <= value <= s["maxValues"][column])
    return hit, len(files)


def main():
    banner("🚀 [Z-Order Clustering] OPTIMIZE table ZORDER BY (user_id, event_day) 와 Data Skipping")
    from pyspark.sql import functions as F

    spark = get_spark()
    events = spark.range(NUM_ROWS).select(
        (F.hash("id", F.lit(1)).bitwiseAND(0x7FFFFFFF) % 10_000).alias("user_id"),
        (F.hash("id", F.lit(2)).bitwiseAND(0x7FFFFFFF) % 365).alias("event_day"),
        (F.col("id") % 1000 * 1.0).alias("amount"),
    )

    layouts = {}

    # A) 무작위 배치
    path_a = fresh_table_path("delta_events_random")
    events.repartition(NUM_FILES).write.format("delta").save(path_a)
    layouts["A) 무작위 배치"] = path_a

    # B) 선형 정렬: (user_id, event_day) 범위로 NUM_FILES 개 파일 분할 후 파일 내부 정렬
    path_b = fresh_table_path("delta_events_linear")
    events.repartitionByRange(NUM_FILES, "user_id", "event_day").sortWithinPartitions("user_id", "event_day") \
        .write.format("delta").save(path_b)
    layouts["B) ORDER BY 선형 정렬"] = path_b

    # C) Z-Order: 무작위 테이블을 OPTIMIZE ZORDER BY 로 재배치. 실습용으로 출력 파일 크기를 작게 잡아 여러 파일로 분할
    path_c = fresh_table_path("delta_events_zorder")
    events.repartition(NUM_FILES).write.format("delta").save(path_c)
    approx_file_bytes = spark.sql(f"DESCRIBE DETAIL delta.`{path_c}`").collect()[0]["sizeInBytes"] // NUM_FILES
    spark.conf.set("spark.sql.shuffle.partitions", str(NUM_FILES))
    spark.conf.set("spark.databricks.delta.optimize.maxFileSize", str(approx_file_bytes))
    spark.conf.set("spark.databricks.delta.optimize.zorder.checkStatsCollection.enabled", "false")
    spark.sql(f"OPTIMIZE delta.`{path_c}` ZORDER BY (user_id, event_day)").collect()
    spark.conf.unset("spark.databricks.delta.optimize.maxFileSize")
    spark.conf.set("spark.sql.shuffle.partitions", "4")
    layouts["C) ZORDER BY (user_id, event_day)"] = path_c

    print(f"\n📊 {NUM_ROWS:,}행 테이블에서 필터별로 읽어야 하는 파일 수 (낮을수록 좋음)")
    print(f"{'레이아웃':<36}{'user_id = ' + str(TARGET_USER):>20}{'event_day = ' + str(TARGET_DAY):>20}")
    results = {}
    for name, path in layouts.items():
        u_hit, n = files_to_scan(path, "user_id", TARGET_USER)
        d_hit, _ = files_to_scan(path, "event_day", TARGET_DAY)
        results[name] = (u_hit / n, d_hit / n)
        print(f"{name:<36}{f'{u_hit}/{n} 파일':>20}{f'{d_hit}/{n} 파일':>20}")

    # 레이아웃이 달라도 쿼리 결과는 같아야 한다
    answers = {spark.read.format("delta").load(p).filter(f"user_id = {TARGET_USER} OR event_day = {TARGET_DAY}").count()
               for p in layouts.values()}

    print("-" * 75)
    print("💡 Z-Order 는 여러 컬럼의 비트를 인터리빙(Z-Curve)해 정렬하므로, 어느 한 컬럼만 필터해도 파일 범위가 좁아진다.")
    print("💡 Z-Order 는 '완벽한' 정렬이 아니다: 파일 경계가 Z-Curve 의 점프 구간에 걸치면 그 파일의 min/max 가 넓어져")
    print("   첫 번째 컬럼보다 두 번째 컬럼의 스킵률이 낮게 나온다. (트레이드오프: 한 컬럼 최적 vs 여러 컬럼 균형)")
    print("💡 권장 사용: 자주 필터링되지만 카디널리티가 높아 디렉터리 파티셔닝이 어려운 2~4개 핵심 컬럼")
    print("   (Delta 3.x 의 Liquid Clustering / Iceberg 의 sort order 도 같은 문제를 푸는 최신 대안)")

    # 자가 검증
    rand, linear, zorder = results.values()
    assert len(answers) == 1, "레이아웃과 무관하게 쿼리 결과는 같아야 합니다"
    assert rand[0] > 0.9 and rand[1] > 0.9, "무작위 배치는 거의 스킵할 수 없어야 합니다"
    assert linear[0] < 0.2 and linear[1] > 0.9, "선형 정렬은 두 번째 컬럼에서 스킵 효과가 사라져야 합니다"
    assert zorder[0] < 0.5 and zorder[1] < linear[1], "Z-Order 는 두 컬럼 모두에서 스킵이 되어야 합니다"
    print("\n🎉 Level 3 - 02 실습 완료!")


if __name__ == "__main__":
    main()
