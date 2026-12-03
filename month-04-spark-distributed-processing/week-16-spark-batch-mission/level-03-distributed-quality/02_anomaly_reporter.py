#!/usr/bin/env python3
"""
Week 16 - Level 3 - 실습 02: 분산 배치 품질 감사 리포트 생성기 (실제 PySpark)

일부러 불량 레코드(결측/음수)를 섞은 데이터를 실제 Spark 집계로 프로파일링하여
격리(quarantine) 건수와 통과율을 계산하고 JSON 감사 리포트를 생성합니다.
"""
import json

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
    print("📜 [Data Quality Audit Report] 실제 집계 기반 배치 감사 리포트")
    print("=" * 75)

    spark = build_spark("week16-l3-report")

    total = 100000
    df = spark.range(0, total).select(
        F.col("id"),
        # id%500==0 → user_id 결측(불량), 그 외 정상
        F.when(F.col("id") % 500 == 0, F.lit(None)).otherwise(
            F.concat(F.lit("U"), (F.col("id") % 1000).cast("string"))
        ).alias("user_id"),
        # id%777==0 → 음수 금액(불량)
        F.when(F.col("id") % 777 == 0, F.lit(-1.0)).otherwise(
            (F.col("id") % 900 + 1) * 1.0
        ).alias("amount_usd"),
    )

    bad_null = df.filter(F.col("user_id").isNull()).count()
    bad_neg = df.filter(F.col("amount_usd") < 0).count()
    bad = df.filter(F.col("user_id").isNull() | (F.col("amount_usd") < 0)).count()
    valid = total - bad
    pass_rate = round(valid / total * 100, 2)

    report = {
        "job_name": "spark_daily_rfm_mart",
        "status": "HEALTHY" if pass_rate >= 99.0 else "DEGRADED",
        "metrics": {
            "total_input_records": total,
            "valid_output_records": valid,
            "quarantined_bad_records": bad,
            "pass_rate_pct": pass_rate,
        },
        "dq_assertions": [
            {"rule": "not_null(user_id)", "violations": bad_null,
             "result": "PASSED" if bad_null == 0 else "QUARANTINED"},
            {"rule": "non_negative(amount_usd)", "violations": bad_neg,
             "result": "PASSED" if bad_neg == 0 else "QUARANTINED"},
        ],
    }

    print(json.dumps(report, indent=2, ensure_ascii=False))

    # 검증: 리포트 수치가 실제 집계와 정합적인지
    assert valid + bad == total, "valid + bad != total"
    assert report["metrics"]["pass_rate_pct"] == pass_rate
    assert bad == bad_null + bad_neg - df.filter(
        F.col("user_id").isNull() & (F.col("amount_usd") < 0)
    ).count(), "포함배제 원리로 계산한 불량 건수 불일치"
    print("\n✅ [Assert] 감사 리포트 수치(통과율/격리 건수)의 정합성 검증 완료.")

    print("\n🎉 Level 3 - 02 실습 완료!")


if __name__ == "__main__":
    main()
