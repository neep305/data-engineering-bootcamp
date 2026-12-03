#!/usr/bin/env python3
"""
Week 15 - Level 3 - 실습 01: repartition() vs coalesce() 실측 (실제 PySpark)

실제 getNumPartitions()로 repartition(셔플로 증감 자유)과 coalesce(셔플 없이 축소만
가능)의 차이를 검증합니다. 특히 coalesce로는 파티션을 '늘릴 수 없음'을 실측합니다.
"""
from pyspark.sql import SparkSession
from pyspark.sql import functions as F


def build_spark(app_name: str) -> SparkSession:
    spark = (
        SparkSession.builder
        .master("local[*]")
        .appName(app_name)
        .config("spark.ui.enabled", "false")
        .config("spark.sql.adaptive.enabled", "false")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")
    return spark


def main():
    print("=" * 75)
    print("🚀 [Partition Strategy] repartition() vs coalesce() 실측 비교")
    print("=" * 75)

    spark = build_spark("week15-l3-repartition")

    # numPartitions 인자로 10개 파티션의 Range 생성 (셔플 Exchange 없이 시작)
    df = spark.range(0, 100000, 1, 10)
    print(f"📦 시작 파티션 수: {df.rdd.getNumPartitions()}")

    # repartition: Full Shuffle → 늘리기/줄이기 모두 가능
    up = df.repartition(100)
    down_rp = df.repartition(4)
    print(f"🔴 repartition(100) → {up.rdd.getNumPartitions()} (Full Shuffle, 증가 가능)")
    print(f"🔴 repartition(4)   → {down_rp.rdd.getNumPartitions()} (Full Shuffle, 균등 재분배)")

    # coalesce: 셔플 없이 인접 파티션 병합 → 축소만 가능
    down_co = df.coalesce(4)
    up_co = df.coalesce(100)  # 현재(10)보다 크게 요청해도 늘어나지 않음!
    print(f"🟢 coalesce(4)      → {down_co.rdd.getNumPartitions()} (셔플 없음, 축소 성공)")
    print(f"🟢 coalesce(100)    → {up_co.rdd.getNumPartitions()} (10→100 요청했으나 늘지 않음!)")

    # 계획 상 repartition에는 Exchange(셔플), coalesce에는 없음
    up_plan = up._jdf.queryExecution().executedPlan().toString()
    co_plan = down_co._jdf.queryExecution().executedPlan().toString()
    print(f"\n🔎 repartition 계획에 Exchange 존재: {'Exchange' in up_plan}")
    print(f"🔎 coalesce 계획에 Exchange 존재  : {'Exchange' in co_plan}")

    print("\n💡 파티션을 '늘려야' 할 때는 반드시 repartition (coalesce는 축소 전용, 셔플 회피용)")

    assert up.rdd.getNumPartitions() == 100
    assert down_co.rdd.getNumPartitions() == 4
    assert up_co.rdd.getNumPartitions() == 10, "coalesce는 파티션을 늘릴 수 없어야 합니다"
    assert "Exchange" in up_plan and "Exchange" not in co_plan
    # 데이터 무결성: 재분배해도 총 행수 불변
    assert up.count() == down_co.count() == 100000
    print("\n✅ [Assert] repartition=셔플/증감가능, coalesce=무셔플/축소전용 실측 확인.")

    print("\n🎉 Level 3 - 01 실습 완료!")


if __name__ == "__main__":
    main()
