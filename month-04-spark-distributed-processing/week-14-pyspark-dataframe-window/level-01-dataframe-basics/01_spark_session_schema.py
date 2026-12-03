#!/usr/bin/env python3
"""
Week 14 - Level 1 - 실습 01: 명시적 StructType 스키마 선언 (실제 PySpark)

실제 SparkSession으로 StructType/StructField를 명시해 DataFrame을 생성하고,
스키마 추론(inferSchema)을 피해야 하는 이유와 명시적 타입 지정 효과를 확인합니다.
"""
from pyspark.sql import SparkSession
from pyspark.sql.types import (
    StructType, StructField, StringType, TimestampType, DecimalType,
)
from decimal import Decimal
from datetime import datetime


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
    print("🚀 [PySpark Schema] 스키마 추론 방지 & 명시적 StructType 선언")
    print("=" * 75)

    spark = build_spark("week14-l1-schema")

    user_schema = StructType([
        StructField("user_id", StringType(), False),
        StructField("event_timestamp", TimestampType(), False),
        StructField("amount", DecimalType(12, 2), True),
        StructField("country_code", StringType(), True),
    ])

    rows = [
        ("U-1001", datetime(2026, 8, 1, 10, 0, 0), Decimal("150000.00"), "KR"),
        ("U-1002", datetime(2026, 8, 1, 11, 30, 0), Decimal("45000.50"), "US"),
        ("U-1003", datetime(2026, 8, 2, 9, 15, 0), None, "KR"),
    ]
    df = spark.createDataFrame(rows, schema=user_schema)

    print("📄 명시적으로 정의된 Spark Schema (df.printSchema()):")
    df.printSchema()
    print("📊 데이터:")
    df.show(truncate=False)

    print("💡 이점: 1) 스키마 추론용 전체 파일 스캔 제거(I/O 절감), "
          "2) 타입 왜곡 방지, 3) Nullable 제약 보장")

    # 실제 스키마 타입 검증
    assert isinstance(df.schema["amount"].dataType, DecimalType)
    assert df.schema["user_id"].nullable is False, "user_id는 non-nullable 이어야 함"
    assert df.count() == 3
    assert df.schema["amount"].dataType.precision == 12
    print("✅ [Assert] 명시적 스키마의 타입/nullable/precision 검증 완료.")

    print("\n🎉 Level 1 - 01 실습 완료!")


if __name__ == "__main__":
    main()
