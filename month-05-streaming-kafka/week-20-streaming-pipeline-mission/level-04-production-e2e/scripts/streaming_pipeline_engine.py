"""
Month 5 Real-Time Streaming Data Pipeline Engine
"""
import sqlite3
import time
from datetime import datetime

class RealTimeStreamingPipelineEngine:
    def __init__(self, db_path: str = "realtime_lakehouse.db"):
        self.db_path = db_path

    def init_sink(self):
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cur.executescript("""
            CREATE TABLE IF NOT EXISTS realtime_orders_mart (
                order_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                amount INT NOT NULL,
                is_fraud INTEGER DEFAULT 0,
                event_time TIMESTAMP NOT NULL,
                sink_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS streaming_metrics (
                batch_id INT PRIMARY KEY,
                processed_count INT,
                fraud_count INT,
                latency_ms REAL
            );
        """)
        conn.commit()
        conn.close()

    def process_incoming_stream_batch(self, raw_events: list, batch_id: int = 1) -> dict:
        t0 = time.perf_counter()
        self.init_sink()
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()

        print(f"🌟 [Month 5 Streaming Engine] Micro-Batch #{batch_id} 수신: {len(raw_events)}건")

        valid_records = []
        fraud_count = 0

        for ev in raw_events:
            amt = ev.get("amount", 0)
            is_fraud = 1 if amt < 0 else 0
            if is_fraud:
                fraud_count += 1
                print(f"  🚨 [Fraud Filtered] 비정상 거래 격리: {ev['order_id']}")
                continue

            valid_records.append((ev["order_id"], ev["user_id"], amt, is_fraud, ev["timestamp"]))

        # 레이크하우스 멱등 적재
        cur.executemany("""
            INSERT INTO realtime_orders_mart (order_id, user_id, amount, is_fraud, event_time)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(order_id) DO UPDATE SET amount=excluded.amount;
        """, valid_records)

        latency_ms = (time.perf_counter() - t0) * 1000
        cur.execute("INSERT OR REPLACE INTO streaming_metrics VALUES (?, ?, ?, ?)", (batch_id, len(valid_records), fraud_count, latency_ms))

        conn.commit()
        conn.close()

        print(f"✅ [SUCCESS] Micro-Batch #{batch_id} 적재 완료 ({len(valid_records)}건, 지연: {latency_ms:.2f}ms)")
        return {"batch_id": batch_id, "clean_records": len(valid_records), "fraud_records": fraud_count, "latency_ms": latency_ms}
