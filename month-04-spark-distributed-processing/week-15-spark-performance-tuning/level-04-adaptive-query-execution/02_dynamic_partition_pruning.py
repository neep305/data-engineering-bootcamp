#!/usr/bin/env python3
"""
Week 15 - Level 4 - 실습 02: Dynamic Partition Pruning (DPP) 실측 (실제 PySpark)

파티션 컬럼(date_id)으로 저장된 팩트 테이블을 차원 테이블과 조인하고 차원에 필터를
걸면, Spark가 런타임에 필요한 팩트 파티션만 스캔(DPP)하는 것을 .explain() 계획의
dynamicpruning 표현식으로 실측 검증합니다.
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
        .config("spark.sql.shuffle.partitions", "8")
        .config("spark.sql.optimizer.dynamicPartitionPruning.enabled", "true")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")
    return spark


def main():
    print("=" * 75)
    print("🚀 [Dynamic Partition Pruning] 차원 필터로 팩트 파티션 런타임 스킵")
    print("=" * 75)

    spark = build_spark("week15-l4-dpp")
    data_dir = tempfile.mkdtemp(prefix="spark_dpp_fact_")

    # 팩트: date_id(0~7) 파티션으로 저장
    fact = spark.range(0, 800000).select(
        F.col("id").alias("sale_id"),
        (F.col("id") % 8).alias("date_id"),
        (F.col("id") % 1000).alias("amount"),
    )
    fact.write.mode("overwrite").partitionBy("date_id").parquet(data_dir)
    fact_tbl = spark.read.parquet(data_dir)

    # 차원: date_id → quarter. Q3에 해당하는 date_id는 4,5 두 개뿐
    dim = spark.createDataFrame(
        [(i, f"Q{(i // 2) + 1}") for i in range(8)],
        schema=["date_id", "quarter"],
    )

    q3 = fact_tbl.join(F.broadcast(dim.filter(F.col("quarter") == "Q3")), on="date_id")

    print("📋 [Physical Plan] 팩트 FileScan의 PartitionFilters에 dynamicpruning 확인:\n")
    q3.explain()

    plan = q3._jdf.queryExecution().executedPlan().toString().lower()
    has_dpp = "dynamicpruning" in plan or "subquerybroadcast" in plan

    print(f"\n🔎 동적 파티션 프루닝(dynamicpruning) 적용 여부: {has_dpp}")
    print("  1) 차원 필터(quarter='Q3')로 date_id 목록(4,5)을 런타임에 추출")
    print("  2) 이 목록을 팩트 스캔에 브로드캐스트 → Q3 파티션만 읽고 나머지는 스킵")

    # 결과 검증: Q3(date_id 4,5)만 남아야 함
    distinct_dates = sorted(r["date_id"] for r in q3.select("date_id").distinct().collect())
    assert has_dpp, "DPP(dynamicpruning)가 물리 계획에 나타나야 합니다"
    assert distinct_dates == [4, 5], f"Q3 파티션만 남아야 함: {distinct_dates}"
    print(f"\n✅ [Assert] DPP 적용 확인 + 결과가 Q3 파티션(date_id {distinct_dates})으로 제한됨.")

    shutil.rmtree(data_dir, ignore_errors=True)
    print("\n🎉 Level 4 - 02 실습 완료!")


if __name__ == "__main__":
    main()
