#!/usr/bin/env python3
"""
Week 15 - Level 3 - 실습 02: bucketBy() 사전 버케팅으로 조인 셔플 회피 (실제 PySpark)

두 테이블을 동일한 버킷 수/키로 bucketBy 저장한 뒤 조인하면, Sort-Merge Join의
Exchange(셔플)가 사라짐을 .explain()으로 실측 검증합니다.
"""
import shutil
import tempfile

from pyspark.sql import SparkSession
from pyspark.sql import functions as F


def build_spark(app_name: str, warehouse: str) -> SparkSession:
    spark = (
        SparkSession.builder
        .master("local[*]")
        .appName(app_name)
        .config("spark.ui.enabled", "false")
        .config("spark.sql.adaptive.enabled", "false")
        .config("spark.sql.shuffle.partitions", "8")
        .config("spark.sql.autoBroadcastJoinThreshold", "-1")
        .config("spark.sql.warehouse.dir", warehouse)
        .enableHiveSupport()
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")
    return spark


def main():
    print("=" * 75)
    print("🚀 [Bucketing] bucketBy 사전 저장으로 조인 시 셔플(Exchange) 제거")
    print("=" * 75)

    warehouse = tempfile.mkdtemp(prefix="spark_bucket_wh_")
    spark = build_spark("week15-l3-bucketing", warehouse)

    n_buckets = 8
    orders = spark.range(0, 200000).select(
        (F.col("id") % 10000).alias("user_id"),
        F.col("id").alias("order_id"),
    )
    users = spark.range(0, 10000).select(
        F.col("id").alias("user_id"),
        F.concat(F.lit("name_"), F.col("id")).alias("user_name"),
    )

    spark.sql("DROP TABLE IF EXISTS bucketed_orders")
    spark.sql("DROP TABLE IF EXISTS bucketed_users")

    # 동일 버킷 수(8) & 동일 키(user_id)로 사전 버케팅 저장
    orders.write.mode("overwrite").bucketBy(n_buckets, "user_id").sortBy("user_id").saveAsTable("bucketed_orders")
    users.write.mode("overwrite").bucketBy(n_buckets, "user_id").sortBy("user_id").saveAsTable("bucketed_users")
    print(f"💾 두 테이블을 각각 {n_buckets}개 버킷(user_id)으로 저장 완료")

    bo = spark.table("bucketed_orders")
    bu = spark.table("bucketed_users")
    joined = bo.join(bu, on="user_id")

    print("\n📋 [Physical Plan] 버킷 테이블 조인 (Exchange가 없어야 함):\n")
    joined.explain()
    plan = joined._jdf.queryExecution().executedPlan().toString()
    n_exchange = plan.count("Exchange")
    print(f"\n🔎 조인 물리 계획의 Exchange(셔플) 수 = {n_exchange}")
    print("✨ 동일 버킷 구조끼리 조인하면 셔플/정렬을 건너뛰고 Merge만 수행 → 대형 조인 가속")

    assert n_exchange == 0, f"버킷 조인에는 셔플이 없어야 합니다 (Exchange={n_exchange})"
    assert joined.count() == 200000
    print("\n✅ [Assert] 버킷 조인에서 Exchange(셔플) 0개 & 결과 행수 검증 완료.")

    spark.sql("DROP TABLE IF EXISTS bucketed_orders")
    spark.sql("DROP TABLE IF EXISTS bucketed_users")
    shutil.rmtree(warehouse, ignore_errors=True)
    shutil.rmtree("metastore_db", ignore_errors=True)

    print("\n🎉 Level 3 - 02 실습 완료!")


if __name__ == "__main__":
    main()
