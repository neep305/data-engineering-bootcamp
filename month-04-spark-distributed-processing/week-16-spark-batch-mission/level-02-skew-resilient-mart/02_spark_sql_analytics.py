#!/usr/bin/env python3
"""
Week 16 - Level 2 - 실습 02: Spark SQL 기반 RFM 지표 및 Cohort 마트 쿼리
"""
import sqlite3

def run_spark_sql_rfm():
    print("=" * 75)
    print("🚀 [Spark SQL Analytics] 분산 SQL을 활용한 RFM 고객 등급 세분화")
    print("=" * 75)

    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE fact_purchases (
            user_id TEXT,
            amount_usd REAL,
            order_date DATE
        );
    """)
    cur.executemany("INSERT INTO fact_purchases VALUES (?, ?, ?)", [
        ("U101", 150.0, "2026-08-30"),
        ("U101", 200.0, "2026-08-31"),
        ("U102", 50.0, "2026-08-15"),
        ("U103", 800.0, "2026-08-29")
    ])

    query = """
        SELECT 
            user_id,
            COUNT(*) AS frequency,
            ROUND(SUM(amount_usd), 2) AS monetary,
            MAX(order_date) AS last_order_date,
            CASE 
                WHEN SUM(amount_usd) >= 500 THEN 'CHAMPION'
                WHEN COUNT(*) >= 2 THEN 'LOYAL_CUSTOMER'
                ELSE 'POTENTIAL'
            END AS rfm_segment
        FROM fact_purchases
        GROUP BY user_id;
    """

    print("📊 [RFM Analysis Result]:")
    print(f"{'User ID':<10} | {'Freq':<5} | {'Monetary ($)':<12} | {'Last Order':<12} | {'Segment':<15}")
    print("-" * 65)
    for r in cur.execute(query):
        print(f"{r[0]:<10} | {r[1]:<5} | {r[2]:<12.2f} | {r[3]:<12} | {r[4]:<15}")

    conn.close()

def main():
    run_spark_sql_rfm()
    print("\n🎉 Level 2 - 02 실습 완료!")

if __name__ == "__main__":
    main()
