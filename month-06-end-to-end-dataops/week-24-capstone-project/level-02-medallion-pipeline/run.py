#!/usr/bin/env python3
"""
Week 24 - Level 2: Medallion Architecture 러너 (실제 PySpark local[*] 파이프라인)

Bronze(원천 JSON) ➔ Silver(정제/중복제거) ➔ Gold(RFM 마트 + Parquet 적재)를
단일 SparkSession 으로 순차 실행합니다.
"""
import os
import sys
import tempfile
from importlib import import_module


def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    m1 = import_module("01_bronze_to_silver_curation")
    m2 = import_module("02_silver_to_gold_mart")

    spark = m1.create_spark_session("capstone-level2-medallion")
    try:
        with tempfile.TemporaryDirectory() as tmp:
            raw_path = os.path.join(tmp, "bronze_raw_logs.json")
            m1._write_sample_bronze_logs(raw_path)

            bronze_df = m1.read_bronze(spark, raw_path)
            silver_df = m1.curate_bronze_to_silver(bronze_df)
            gold_df = m2.build_gold_rfm_mart(silver_df)

            print("\n📊 [Gold Customer RFM Mart]")
            gold_df.show(truncate=False)

            gold_out = os.path.join(tmp, "gold_rfm_mart")
            m2.write_gold_parquet(gold_df, gold_out)
    finally:
        spark.stop()

    print("\n🎉 Week 24 - Level 2 실습 완료!")


if __name__ == "__main__":
    main()
