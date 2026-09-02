#!/usr/bin/env python3
"""
Week 22 - Level 2 - 실습 02: Lakehouse Time Travel 과거 스냅샷 쿼리
"""
def explain_time_travel_queries():
    print("=" * 75)
    print("🚀 [Lakehouse Time Travel] 스냅샷 기반 과거 데이터 재현 쿼리")
    print("=" * 75)

    examples = """
    -- 1. 특정 버전 시점의 스냅샷 쿼리 (SQL)
    SELECT * FROM delta_customer_silver VERSION AS OF 12;

    -- 2. 특정 시각 기준 타임 트래블 쿼리 (PySpark DataFrame)
    df_yesterday = spark.read \\
        .format("delta") \\
        .option("timestampAsOf", "2026-08-30 00:00:00") \\
        .load("s3://de-lakehouse/silver/customer")

    -- 3. 잘못된 대량 UPDATE 발생 시 즉시 과거 버전으로 롤백 (RESTORE)
    RESTORE TABLE delta_customer_silver TO VERSION AS OF 11;
    """
    print(examples)
    print("-" * 75)
    print("💡 이점: 백업/복구 절차 없이 메타데이터 로그 포인터 이동만으로 1초 만에 롤백 가능!")

def main():
    explain_time_travel_queries()
    print("\n🎉 Level 2 - 02 실습 완료!")

if __name__ == "__main__":
    main()
