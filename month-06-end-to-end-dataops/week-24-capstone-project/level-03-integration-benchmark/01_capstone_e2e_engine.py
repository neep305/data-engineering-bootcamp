#!/usr/bin/env python3
"""
Week 24 - Level 3 - 실습 01: Capstone E2E Pipeline Engine
"""
import sqlite3
import time

class CapstoneMasterEngine:
    def __init__(self, db_path: str = ":memory:"):
        self.conn = sqlite3.connect(db_path)
        self._init_tables()

    def _init_tables(self):
        cur = self.conn.cursor()
        cur.executescript("""
            CREATE TABLE IF NOT EXISTS bronze_raw_events (event_id TEXT PRIMARY KEY, payload TEXT);
            CREATE TABLE IF NOT EXISTS silver_orders (order_id TEXT PRIMARY KEY, user_id TEXT, amount INT, dt DATE);
            CREATE TABLE IF NOT EXISTS gold_user_mart (user_id TEXT PRIMARY KEY, total_spend INT, order_cnt INT);
        """)
        self.conn.commit()

    def run_full_pipeline(self, raw_events: list):
        t0 = time.perf_counter()
        cur = self.conn.cursor()

        # 1. Bronze Ingest
        for ev in raw_events:
            cur.execute("INSERT OR REPLACE INTO bronze_raw_events VALUES (?, ?)", (ev["event_id"], str(ev)))

        # 2. Silver Transform & Cleanse
        for ev in raw_events:
            if ev.get("amount", 0) > 0 and ev.get("user_id"):
                cur.execute("""
                    INSERT INTO silver_orders VALUES (?, ?, ?, ?)
                    ON CONFLICT(order_id) DO UPDATE SET amount=excluded.amount;
                """, (ev["event_id"], ev["user_id"], ev["amount"], "2026-08-30"))

        # 3. Gold Mart Aggregate
        cur.execute("""
            INSERT INTO gold_user_mart (user_id, total_spend, order_cnt)
            SELECT user_id, SUM(amount), COUNT(*) FROM silver_orders GROUP BY user_id
            ON CONFLICT(user_id) DO UPDATE SET 
                total_spend=excluded.total_spend, 
                order_cnt=excluded.order_cnt;
        """)

        self.conn.commit()
        latency_ms = (time.perf_counter() - t0) * 1000
        return {"status": "SUCCESS", "latency_ms": latency_ms}

def main():
    print("=" * 75)
    print("🚀 [Capstone Engine] Bronze ➔ Silver ➔ Gold E2E 통합 파이프라인")
    print("=" * 75)
    engine = CapstoneMasterEngine()
    data = [
        {"event_id": "E1", "user_id": "U100", "amount": 50000},
        {"event_id": "E2", "user_id": "U100", "amount": 75000},
        {"event_id": "E3", "user_id": "U200", "amount": 120000}
    ]
    res = engine.run_full_pipeline(data)
    print(f"✅ 실행 결과: {res}")
    print("\n🎉 Level 3 - 01 실습 완료!")

if __name__ == "__main__":
    main()
