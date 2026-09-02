#!/usr/bin/env python3
"""
Week 20 - Level 3 - 실습 01: Real-time Lakehouse Streaming Sink (Delta/Parquet Partitioning)
"""
import sqlite3

def write_stream_to_lakehouse(conn, clean_events: list):
    print("=" * 75)
    print("🚀 [Lakehouse Sink] 정제된 실시간 스트림 데이터 레이크하우스 테이블 저장")
    print("=" * 75)

    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS realtime_lakehouse_sales (
            event_id TEXT PRIMARY KEY,
            user_id TEXT,
            amount INT,
            event_type TEXT,
            event_time TIMESTAMP,
            _sink_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)

    for ev in clean_events:
        cur.execute("""
            INSERT INTO realtime_lakehouse_sales (event_id, user_id, amount, event_type, event_time)
            VALUES (:event_id, :user_id, :amount, :event_type, :timestamp)
            ON CONFLICT(event_id) DO NOTHING;
        """, ev)

    conn.commit()
    cur.execute("SELECT COUNT(*) FROM realtime_lakehouse_sales")
    print(f"✅ 레이크하우스 스트리밍 싱크 적재 완료: 총 {cur.fetchone()[0]}행")

def main():
    conn = sqlite3.connect(":memory:")
    sample = [
        {"event_id": "L1", "user_id": "U1", "amount": 50000, "event_type": "PAYMENT", "timestamp": "2026-08-30T15:00:00"}
    ]
    write_stream_to_lakehouse(conn, sample)
    conn.close()
    print("🎉 Level 3 - 01 실습 완료!")

if __name__ == "__main__":
    main()
