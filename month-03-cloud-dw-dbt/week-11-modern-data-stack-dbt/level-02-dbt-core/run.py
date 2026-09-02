#!/usr/bin/env python3
"""
Week 11 - Level 2: dbt Intermediate & Mart 모델 파이프라인 컴파일 및 실행
"""
import sqlite3

def main():
    print("=" * 75)
    print("🚀 [dbt Models & Marts] stg_orders ➔ int_user_orders & fct_daily_sales")
    print("=" * 75)

    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()

    # Raw 소스 & Staging 뷰 생성
    cur.execute("CREATE TABLE raw_orders (id INT, user_id TEXT, order_date TEXT, status TEXT, amount_cents INT)")
    cur.executemany("INSERT INTO raw_orders VALUES (?, ?, ?, ?, ?)", [
        (1, "U1", "2026-08-30", "completed", 50000),
        (2, "U2", "2026-08-30", "completed", 80000),
        (3, "U1", "2026-08-31", "completed", 120000),
        (4, "U3", "2026-08-31", "cancelled", 99000)
    ])
    cur.execute("CREATE VIEW stg_orders AS SELECT id AS order_id, user_id, order_date, status, amount_cents / 100.0 AS amount_usd FROM raw_orders WHERE status != 'cancelled'")

    # 1. Intermediate View 생성
    cur.execute("""
        CREATE VIEW int_user_orders AS
        SELECT user_id, COUNT(order_id) AS total_orders, SUM(amount_usd) AS total_spend_usd, MIN(order_date) AS first_order_date, MAX(order_date) AS latest_order_date
        FROM stg_orders GROUP BY user_id;
    """)

    # 2. Mart Table 생성
    cur.execute("""
        CREATE TABLE fct_daily_sales AS
        SELECT order_date, COUNT(order_id) AS total_orders, SUM(amount_usd) AS gross_revenue_usd, AVG(amount_usd) AS aov_usd
        FROM stg_orders GROUP BY order_date;
    """)

    print("📊 [Mart] `fct_daily_sales` 테이블 생성 결과:")
    for r in cur.execute("SELECT * FROM fct_daily_sales"):
        print("  •", r)

    print("\n👥 [Intermediate] `int_user_orders` 뷰 결과:")
    for r in cur.execute("SELECT * FROM int_user_orders"):
        print("  •", r)

    conn.close()
    print("\n🎉 Level 2 dbt Core 모델링 실습 완료!")

if __name__ == "__main__":
    main()
