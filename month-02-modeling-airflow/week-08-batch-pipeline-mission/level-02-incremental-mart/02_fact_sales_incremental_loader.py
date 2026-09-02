#!/usr/bin/env python3
"""
Week 08 - Level 2 - 실습 02: Fact Sales 증분 멱등 적재 (Incremental UPSERT)
"""
import sqlite3

def load_fact_sales_incremental(conn, sales_batch: list, batch_date: str):
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS fact_daily_orders (
            order_id TEXT PRIMARY KEY,
            customer_id TEXT NOT NULL,
            amount INTEGER NOT NULL,
            batch_date TEXT NOT NULL,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)

    upsert_sql = """
        INSERT INTO fact_daily_orders (order_id, customer_id, amount, batch_date, updated_at)
        VALUES (:order_id, :customer_id, :amount, :batch_date, CURRENT_TIMESTAMP)
        ON CONFLICT(order_id) DO UPDATE SET
            amount = excluded.amount,
            batch_date = excluded.batch_date,
            updated_at = CURRENT_TIMESTAMP;
    """

    for item in sales_batch:
        item["batch_date"] = batch_date
        cur.execute(upsert_sql, item)

    conn.commit()
    print(f"💾 [Fact Load] {len(sales_batch)}건 주문 팩트 멱등 적재 완료 (Batch: {batch_date})")

def main():
    print("=" * 70)
    print("🚀 [Level 2-02] Fact Sales 증분 멱등 적재")
    print("=" * 70)
    conn = sqlite3.connect(":memory:")

    batch = [
        {"order_id": "ORD-01", "customer_id": "C-1", "amount": 50000},
        {"order_id": "ORD-02", "customer_id": "C-2", "amount": 120000}
    ]
    load_fact_sales_incremental(conn, batch, "2026-08-30")

    # 동일 배치 재실행 (중복 생성 없이 멱등성 검증)
    load_fact_sales_incremental(conn, batch, "2026-08-30")

    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM fact_daily_orders")
    print(f"📊 최종 팩트 테이블 총 행 수 (기대값=2): {cur.fetchone()[0]}행")

    conn.close()
    print("\n🎉 Level 2 - 02 실습 완료!")

if __name__ == "__main__":
    main()
