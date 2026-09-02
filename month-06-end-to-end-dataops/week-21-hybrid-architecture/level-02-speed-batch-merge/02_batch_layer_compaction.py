#!/usr/bin/env python3
"""
Week 21 - Level 2 - 실습 02: 배치 레이어(Batch Layer) 정밀 일괄 집계 테이블
"""
import sqlite3

def init_batch_layer_db(conn):
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS batch_layer_master (
            user_id TEXT,
            amount INT,
            event_time TIMESTAMP
        );
    """)
    # 과거 완벽하게 정제된 콜드(Cold) 데이터
    cur.executemany("INSERT INTO batch_layer_master VALUES (?, ?, ?)", [
        ("U101", 100000, "2026-08-30 10:00:00"),
        ("U103", 80000, "2026-08-30 14:00:00")
    ])
    conn.commit()
    print("📦 [Batch Layer] 정제 완료된 콜드(Cold) 마스터 데이터 2건 준비 완료")

def main():
    conn = sqlite3.connect(":memory:")
    init_batch_layer_db(conn)
    conn.close()
    print("🎉 Level 2 - 02 실습 완료!")

if __name__ == "__main__":
    main()
