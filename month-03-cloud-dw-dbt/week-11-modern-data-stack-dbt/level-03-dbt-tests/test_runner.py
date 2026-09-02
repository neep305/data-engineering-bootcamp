#!/usr/bin/env python3
"""
Week 11 - Level 3: dbt test (Generic & Singular Tests) 실행 시뮬레이터
"""
import sqlite3

def run_dbt_tests(conn):
    print("=" * 75)
    print("🧪 [dbt test Simulator] Generic & Singular Tests 실행")
    print("=" * 75)
    cur = conn.cursor()

    tests = [
        ("Generic: unique(stg_orders.order_id)", "SELECT order_id FROM stg_orders GROUP BY order_id HAVING COUNT(*) > 1"),
        ("Generic: not_null(stg_orders.order_id)", "SELECT * FROM stg_orders WHERE order_id IS NULL"),
        ("Generic: accepted_values(stg_orders.status)", "SELECT * FROM stg_orders WHERE status NOT IN ('completed', 'pending', 'returned')"),
        ("Singular: assert_total_amount_positive", "SELECT order_id, amount_usd FROM stg_orders WHERE amount_usd <= 0")
    ]

    all_passed = True
    for test_name, query in tests:
        cur.execute(query)
        failed_rows = cur.fetchall()
        if len(failed_rows) == 0:
            print(f"  🟢 [PASS] {test_name}")
        else:
            all_passed = False
            print(f"  ❌ [FAIL] {test_name} ➔ {len(failed_rows)}건 위반 데이터 검출: {failed_rows}")

    print("-" * 75)
    if all_passed:
        print("🎉 모든 dbt 데이터 품질 테스트 통과 (0 errors)")
    else:
        print("🚨 일부 dbt 테스트가 실패했습니다.")

def main():
    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()
    cur.execute("CREATE TABLE raw_orders (id INT, user_id TEXT, order_date TEXT, status TEXT, amount_cents INT)")
    cur.executemany("INSERT INTO raw_orders VALUES (?, ?, ?, ?, ?)", [
        (1, "U1", "2026-08-30", "completed", 50000),
        (2, "U2", "2026-08-30", "pending", 80000)
    ])
    cur.execute("CREATE VIEW stg_orders AS SELECT id AS order_id, user_id, order_date, status, amount_cents / 100.0 AS amount_usd FROM raw_orders")
    
    run_dbt_tests(conn)
    conn.close()
    print("\n🎉 Level 3 dbt Tests 실습 완료!")

if __name__ == "__main__":
    main()
