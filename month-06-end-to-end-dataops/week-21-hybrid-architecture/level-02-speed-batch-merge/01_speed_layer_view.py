#!/usr/bin/env python3
"""
Week 21 - Level 2 - 실습 01: 스피드 레이어(Speed Layer) 실시간 뷰
"""
import sqlite3

def init_speed_layer_db(conn):
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS speed_layer_realtime (
            user_id TEXT,
            amount INT,
            event_time TIMESTAMP
        );
    """)
    # 실시간 유입된 최근 15분 데이터
    cur.executemany("INSERT INTO speed_layer_realtime VALUES (?, ?, ?)", [
        ("U101", 30000, "2026-08-30 23:45:00"),
        ("U102", 50000, "2026-08-30 23:50:00")
    ])
    conn.commit()
    print("⚡ [Speed Layer] 실시간 핫(Hot) 데이터 2건 준비 완료")

def main():
    conn = sqlite3.connect(":memory:")
    init_speed_layer_db(conn)
    conn.close()
    print("🎉 Level 2 - 01 실습 완료!")

if __name__ == "__main__":
    main()
