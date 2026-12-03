#!/usr/bin/env python3
"""
Week 13 - Level 2 - 실습 03: DAG Scheduler 셔플 경계 시각화 (실제 PySpark)

실제 DataFrame groupBy 잡의 물리 계획(explain)에서 Exchange(=셔플)가 Stage 경계임을
확인하고, 동일 잡의 RDD 계보(toDebugString)에서 셔플 경계(+-)로 Stage가 나뉘는 것을
함께 시각화합니다.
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
        .config("spark.sql.adaptive.enabled", "false")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")
    return spark


def main():
    print("=" * 75)
    print("🚀 [DAG Scheduler] 실제 셔플 경계(Exchange)에 따른 Stage 분할 시각화")
    print("=" * 75)

    spark = build_spark("week13-l2-dag-visualizer")

    # WordCount 성격의 잡: 읽기(Stage 0) → Exchange(셔플) → 집계(Stage 1)
    df = spark.range(0, 200000).withColumn("word_id", F.col("id") % 1000)
    agg = df.groupBy("word_id").agg(F.count("*").alias("freq"))

    print("📋 [Physical Plan] 'Exchange hashpartitioning' 지점이 Stage 경계입니다:\n")
    agg.explain(mode="formatted")

    plan_str = agg._jdf.queryExecution().executedPlan().toString()
    exchanges = plan_str.count("Exchange")
    print(f"\n🔎 물리 계획에서 발견된 Exchange(셔플) 수: {exchanges}")

    print("\n📋 [RDD 계보] 동일 잡의 셔플 경계(+- 로 Stage 분기):\n")
    dbg = agg.rdd.toDebugString().decode()
    print(dbg)

    print("\n💡 핵심: groupBy/join/distinct 등 Wide 연산이 나오는 순간 DAG 스케줄러는")
    print("   Exchange(셔플)를 삽입하고 새로운 Stage를 생성합니다.")

    # 검증: 셔플이 실제로 존재하고, 집계 결과가 올바른지
    assert exchanges >= 1, "groupBy 잡에는 Exchange(셔플)가 있어야 합니다"
    assert agg.count() == 1000, "groupBy 결과 그룹 수가 1000이 아닙니다"
    print("\n✅ [Assert] Exchange 셔플 경계 존재 및 집계 그룹 수(1000) 검증 완료.")

    print("\n🎉 Level 2 - 03 실습 완료!")


if __name__ == "__main__":
    main()
