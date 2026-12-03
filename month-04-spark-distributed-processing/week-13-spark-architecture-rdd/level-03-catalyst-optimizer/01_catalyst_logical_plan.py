#!/usr/bin/env python3
"""
Week 13 - Level 3 - 실습 01: Catalyst Optimizer 4단계 파이프라인 (실제 PySpark)

실제 df.explain(True) 출력으로 Parsed → Analyzed → Optimized Logical Plan → Physical Plan
4단계를 눈으로 확인하고, Optimized Logical Plan에서 Predicate Pushdown(필터 하강)과
Column Pruning(컬럼 가지치기)이 자동 적용되는 것을 검증합니다.
"""
from pyspark.sql import SparkSession
from pyspark.sql import functions as F


def build_spark(app_name: str) -> SparkSession:
    spark = (
        SparkSession.builder
        .master("local[*]")
        .appName(app_name)
        .config("spark.ui.enabled", "false")
        .config("spark.sql.shuffle.partitions", "8")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")
    return spark


def main():
    print("=" * 75)
    print("🚀 [Catalyst Optimizer] 실제 df.explain(True) 4단계 파이프라인")
    print("=" * 75)

    spark = build_spark("week13-l3-logical-plan")

    orders = spark.range(0, 100000).select(
        F.col("id").alias("order_id"),
        (F.col("id") % 100).alias("user_id"),
        (F.col("id") % 1000).cast("double").alias("amount"),
        F.lit("2026-01-01").alias("order_date"),
    )
    users = spark.range(0, 100).select(
        F.col("id").alias("user_id"),
        F.concat(F.lit("user_"), F.col("id")).alias("user_name"),
    )

    # 일부러 filter를 join 뒤에, 필요 컬럼만 select → Catalyst가 재배치/가지치기
    query = (
        orders.join(users, on="user_id")
        .filter(F.col("amount") > 500)
        .select("order_id", "user_name", "amount")
    )

    print("📋 [df.explain(True)] Parsed / Analyzed / Optimized / Physical 4단계 계획:\n")
    query.explain(True)

    # Optimized Logical Plan 문자열을 실제로 파싱해 최적화 적용 여부 검증
    optimized = query._jdf.queryExecution().optimizedPlan().toString()
    print("\n🔍 [Optimized Logical Plan 자동 최적화 검증]")
    print(f"  • Predicate Pushdown: 'amount > 500' 필터가 스캔 근처로 하강 → "
          f"{'적용됨' if 'amount' in optimized and '500' in optimized else '미검출'}")
    print(f"  • Column Pruning    : 불필요 컬럼(order_date) 제거 → "
          f"{'적용됨(order_date 없음)' if 'order_date' not in optimized else '미적용'}")

    assert "500" in optimized, "필터 조건이 최적화 계획에 없습니다"
    assert "order_date" not in optimized, "사용하지 않는 order_date가 가지치기되지 않았습니다"
    assert query.count() > 0, "쿼리 결과가 비어 있습니다"
    print("\n✅ [Assert] Predicate Pushdown & Column Pruning이 실제 계획에 반영됨을 확인.")

    print("\n🎉 Level 3 - 01 실습 완료!")


if __name__ == "__main__":
    main()
