#!/usr/bin/env python3
"""
Week 13 - Level 3 - 실습 02: Physical Plan & WholeStageCodegen 해독 (실제 PySpark)

실제 df.explain("formatted") 출력에서 WholeStageCodegen(코드젠 id), Exchange(셔플),
HashAggregate(부분/최종 집계)를 직접 확인하고 각 기호의 의미를 해석합니다.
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
    print("🚀 [Physical Plan] 실제 df.explain('formatted') & WholeStageCodegen 해독")
    print("=" * 75)

    spark = build_spark("week13-l3-physical-plan")

    df = spark.range(0, 500000).select(
        (F.col("id") % 100).alias("user_id"),
        (F.col("id") % 1000).cast("double").alias("amount"),
    )
    agg = (
        df.filter(F.col("amount") > 0)
        .groupBy("user_id")
        .agg(F.sum("amount").alias("total_amount"))
    )

    print("📋 [Physical Plan - formatted]:\n")
    agg.explain(mode="formatted")

    plan = agg._jdf.queryExecution().executedPlan().toString()
    # executedPlan 문자열에는 WholeStageCodegen이 "*(n)" 마커로 표시됨
    has_codegen = "WholeStageCodegen" in plan or "*(" in plan
    has_exchange = "Exchange" in plan
    has_hashagg = "HashAggregate" in plan

    print("\n🔍 [실행 계획 핵심 기호 해석]")
    print(f"  • WholeStageCodegen (*(n)/codegen id) : {'✔' if has_codegen else '✘'} "
          "여러 연산을 하나의 JVM 바이트코드로 컴파일 → CPU 캐시 효율 극대화")
    print(f"  • Exchange (hashpartitioning)         : {'✔' if has_exchange else '✘'} "
          "네트워크 셔플 발생 지점 = Stage 경계")
    print(f"  • HashAggregate (partial → final)     : {'✔' if has_hashagg else '✘'} "
          "Map단 부분집계 후 Reduce단 최종집계 (셔플 데이터 절감)")

    assert has_exchange, "groupBy 잡에 Exchange가 있어야 합니다"
    assert has_hashagg, "집계 잡에 HashAggregate가 있어야 합니다"
    assert has_codegen, "WholeStageCodegen이 적용되어야 합니다"
    print("\n✅ [Assert] Codegen / Exchange / HashAggregate 존재를 실제 계획에서 확인.")

    print("\n🎉 Level 3 - 02 실습 완료!")


if __name__ == "__main__":
    main()
