#!/usr/bin/env python3
"""
Week 19 - Level 4 - 실습 02: foreachBatch 기반 멱등적 RDBMS / DW 마트 적재
"""
import sqlite3

def idempotent_foreach_batch_sink(micro_batch_df: list, batch_id: int, db_path: str = ":memory:"):
    print("=" * 75)
    print(f"🚀 [foreachBatch Sink] Micro-Batch #{batch_id} 멱등 적재 (Idempotent Merge)")
    print("=" * 75)

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS realtime_sales_sink (
            order_id TEXT PRIMARY KEY,
            user_id TEXT,
            amount INT,
            processed_batch_id INT
        );
    """)

    # 멱등적 UPSERT (재시도 시에도 중복 생성 없음)
    for row in micro_batch_df:
        cur.execute("""
            INSERT INTO realtime_sales_sink VALUES (?, ?, ?, ?)
            ON CONFLICT(order_id) DO UPDATE SET 
                amount=excluded.amount, 
                processed_batch_id=excluded.processed_batch_id;
        """, (row["order_id"], row["user_id"], row["amount"], batch_id))

    conn.commit()
    print(f"✅ Micro-Batch #{batch_id}의 {len(micro_batch_df)}건 데이터가 멱등 적재 완료되었습니다.")
    conn.close()

def main():
    batch = [{"order_id": "ORD-1", "user_id": "U1", "amount": 50000}, {"order_id": "ORD-2", "user_id": "U2", "amount": 80000}]
    idempotent_foreach_batch_sink(batch, batch_id=1)
    # 동일 배치 재전송 시뮬레이션
    idempotent_foreach_batch_sink(batch, batch_id=1)
    print("\n🎉 Level 4 - 02 실습 완료!")

if __name__ == "__main__":
    main()
