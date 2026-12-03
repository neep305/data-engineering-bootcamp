#!/usr/bin/env python3
"""
Week 15 - Level 2 - 실습 02: Sort-Merge Join 3단계(Shuffle-Sort-Merge) 분석 (실제 PySpark)

대형-대형 조인에서 autoBroadcast를 꺼 SMJ를 강제하고, .explain()에서 Exchange(셔플) →
Sort(정렬) → SortMergeJoin(병합) 3단계가 물리 계획에 나타남을 확인합니다.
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
        .config("spark.sql.shuffle.partitions", "8")
        .config("spark.sql.autoBroadcastJoinThreshold", "-1")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")
    return spark


def main():
    print("=" * 75)
    print("🚀 [Sort-Merge Join] 대형-대형 조인의 Shuffle → Sort → Merge 3단계 분석")
    print("=" * 75)

    spark = build_spark("week15-l2-smj")

    left = spark.range(0, 500_000).select(
        (F.col("id") % 50000).alias("user_id"),
        F.col("id").alias("order_id"),
    )
    right = spark.range(0, 300_000).select(
        (F.col("id") % 50000).alias("user_id"),
        (F.col("id") % 1000).alias("visit_cnt"),
    )

    smj = left.join(right, on="user_id")
    print("📋 [Physical Plan] SortMergeJoin: Exchange(셔플) + Sort(정렬) 확인:\n")
    smj.explain(mode="formatted")

    plan = smj._jdf.queryExecution().executedPlan().toString()
    has_smj = "SortMergeJoin" in plan
    n_exchange = plan.count("Exchange")
    n_sort = plan.count("Sort ")  # "Sort [" 노드

    print(f"\n🔎 SortMergeJoin={has_smj} | Exchange(셔플) 수={n_exchange} | Sort 노드 수≈{n_sort}")
    print("⚙️ 1) Shuffle: 양측을 user_id 해시로 재분배  2) Sort: 파티션 내 정렬  3) Merge: 병합 매칭")
    print("💡 팁: 자주 조인되는 대형 테이블은 bucketBy로 사전 저장하면 셔플/정렬을 생략할 수 있음")

    assert has_smj, "대형-대형 조인은 SortMergeJoin 이어야 합니다"
    assert n_exchange >= 2, "SMJ는 양측 각각 셔플(Exchange)이 필요합니다"
    assert smj.count() > 0
    print("\n✅ [Assert] SMJ + 양측 Exchange(셔플) 존재를 물리 계획에서 확인.")

    print("\n🎉 Level 2 - 02 실습 완료!")


if __name__ == "__main__":
    main()
