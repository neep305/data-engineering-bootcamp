#!/usr/bin/env python3
"""
Week 11 - Level 1: dbt DAG 컴파일 및 Staging 뷰 생성 시뮬레이터
"""
import sqlite3
import os

def main():
    print("=" * 75)
    print("🚀 [dbt Core Basics] dbt run --models staging.stg_orders 시뮬레이터")
    print("=" * 75)

    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()

    # 1. Raw 소스 테이블 준비
    cur.execute("""
        CREATE TABLE raw_orders (
            id INT PRIMARY KEY,
            user_id TEXT,
            order_date TEXT,
            status TEXT,
            amount_cents INT
        );
    """)
    cur.executemany("INSERT INTO raw_orders VALUES (?, ?, ?, ?, ?)", [
        (1, "U1", "2026-08-30", "completed", 50000),
        (2, "U2", "2026-08-30", "cancelled", 30000),
        (3, "U1", "2026-08-31", "completed", 120000)
    ])

    # 2. dbt Staging View 컴파일 및 실행
    cur.execute("""
        CREATE VIEW stg_orders AS
        SELECT 
            id AS order_id,
            user_id,
            order_date,
            status,
            amount_cents / 100.0 AS amount_usd
        FROM raw_orders
        WHERE status != 'cancelled';
    """)

    print("✅ [dbt compile & run] VIEW `stg_orders` 성공적으로 생성됨")
    print("\n📊 stg_orders 뷰 쿼리 결과:")
    for r in cur.execute("SELECT * FROM stg_orders"):
        print("  •", r)

    conn.close()
    print("\n🎉 Level 1 dbt Staging 실습 완료!")

if __name__ == "__main__":
    main()
