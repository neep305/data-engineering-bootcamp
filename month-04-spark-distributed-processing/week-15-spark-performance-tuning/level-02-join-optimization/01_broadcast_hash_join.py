#!/usr/bin/env python3
"""
Week 15 - Level 2 - 실습 01: Broadcast Hash Join으로 셔플 제거 (실제 PySpark)

동일한 조인을 (A) 기본 셔플 조인과 (B) broadcast() 힌트로 각각 실행하고, .explain()으로
(A)에는 Exchange(셔플)가, (B)에는 BroadcastHashJoin(셔플 0)이 나타남을 증명합니다.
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
        # 자동 브로드캐스트를 꺼서, 힌트 없는 조인이 반드시 셔플(SMJ)이 되도록 강제
        .config("spark.sql.autoBroadcastJoinThreshold", "-1")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")
    return spark


def main():
    print("=" * 75)
    print("🚀 [Broadcast Hash Join] broadcast() 힌트로 팩트 조인 셔플 완전 제거")
    print("=" * 75)

    spark = build_spark("week15-l2-bhj")

    fact = spark.range(0, 1_000_000).select(
        F.col("id").alias("order_id"),
        (F.col("id") % 100).alias("country_id"),
        (F.col("id") % 1000).alias("amount"),
    )
    dim = spark.range(0, 100).select(
        F.col("id").alias("country_id"),
        F.concat(F.lit("C_"), F.col("id")).alias("country_name"),
    )

    # (A) 기본 조인: autoBroadcast=-1 이므로 Sort-Merge Join + Exchange 발생
    shuffle_join = fact.join(dim, on="country_id")
    plan_a = shuffle_join._jdf.queryExecution().executedPlan().toString()
    print("🔴 [A] 기본 조인 물리 계획 (Exchange=셔플 발생):")
    shuffle_join.explain()

    # (B) broadcast 힌트: 소형 dim을 전 익스큐터에 복제 → BroadcastHashJoin
    bhj = fact.join(F.broadcast(dim), on="country_id")
    plan_b = bhj._jdf.queryExecution().executedPlan().toString()
    print("\n🟢 [B] broadcast() 조인 물리 계획 (BroadcastHashJoin, 팩트 셔플 0):")
    bhj.explain()

    a_has_smj = "SortMergeJoin" in plan_a
    a_exchanges = plan_a.count("Exchange")
    b_has_bhj = "BroadcastHashJoin" in plan_b
    b_exchanges = plan_b.count("Exchange")  # BroadcastExchange만 존재(소형 dim), 팩트 셔플 없음

    print(f"\n🔎 [A] SortMergeJoin={a_has_smj}, Exchange 수={a_exchanges}")
    print(f"🔎 [B] BroadcastHashJoin={b_has_bhj}, (대형 팩트에 대한 shuffle Exchange 없음)")

    # 결과 동일성 + 계획 차이 검증
    assert a_has_smj and a_exchanges >= 2, "기본 조인은 양측 셔플(SMJ)이어야 합니다"
    assert b_has_bhj, "broadcast 힌트 조인은 BroadcastHashJoin이어야 합니다"
    assert "SortMergeJoin" not in plan_b, "broadcast 조인에는 SMJ 셔플이 없어야 합니다"
    assert shuffle_join.count() == bhj.count() == 1_000_000
    print("\n✅ [Assert] 기본=SMJ+셔플 / broadcast=BHJ(셔플 제거), 결과 행수 동일 확인.")

    print("\n🎉 Level 2 - 01 실습 완료!")


if __name__ == "__main__":
    main()
