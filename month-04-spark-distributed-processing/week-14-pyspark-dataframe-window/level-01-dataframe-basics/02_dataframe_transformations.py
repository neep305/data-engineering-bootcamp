#!/usr/bin/env python3
"""
Week 14 - Level 1 - 실습 02: DataFrame 변환 - withColumn / when-otherwise / filter (실제 PySpark)

실제 DataFrame API로 불량 데이터를 filter 하고, when/otherwise 로 VIP 등급(tier)
파생 컬럼을 withColumn 으로 추가합니다.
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
    print("🚀 [DataFrame Transformations] withColumn · when/otherwise · filter")
    print("=" * 75)

    spark = build_spark("week14-l1-transform")

    raw = spark.createDataFrame(
        [
            ("U1", 150000, "KR"),
            ("U2", 45000, "US"),
            ("U3", -100, "KR"),   # 불량(음수 금액)
            ("U4", 800000, "KR"),
        ],
        schema=["user_id", "amount", "country"],
    )

    cleaned = (
        raw.filter(F.col("amount") > 0)
        .withColumn(
            "tier",
            F.when(F.col("amount") >= 500000, F.lit("PLATINUM"))
            .when(F.col("amount") >= 100000, F.lit("GOLD"))
            .otherwise(F.lit("SILVER")),
        )
    )

    print("📊 [DataFrame Result] 변환 완료 데이터:")
    cleaned.show(truncate=False)

    result = {r["user_id"]: r["tier"] for r in cleaned.collect()}
    assert "U3" not in result, "음수 금액 U3가 필터링되지 않았습니다"
    assert result["U4"] == "PLATINUM", "80만원은 PLATINUM 이어야 함"
    assert result["U1"] == "GOLD" and result["U2"] == "SILVER"
    assert cleaned.count() == 3
    print("✅ [Assert] filter(불량 제거) & when/otherwise 등급 분류 검증 완료.")

    print("\n🎉 Level 1 - 02 실습 완료!")


if __name__ == "__main__":
    main()
