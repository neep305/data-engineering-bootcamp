"""
Month 2 Production Batch Pipeline Core Engine
"""
import sqlite3
import json
import os
from datetime import datetime

class Month2BatchPipeline:
    def __init__(self, db_path: str = "production_dw.db"):
        self.db_path = db_path

    def init_schema(self):
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cur.executescript("""
            CREATE TABLE IF NOT EXISTS dim_user_scd2 (
                user_sk INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                tier TEXT NOT NULL,
                city TEXT NOT NULL,
                effective_from TEXT NOT NULL,
                effective_to TEXT NOT NULL,
                is_current INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS fact_daily_sales (
                order_id TEXT PRIMARY KEY,
                user_sk INTEGER NOT NULL,
                amount INTEGER NOT NULL,
                batch_date TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS pipeline_audit_log (
                run_id TEXT PRIMARY KEY,
                batch_date TEXT NOT NULL,
                status TEXT NOT NULL,
                total_records INT NOT NULL,
                duration_ms INT NOT NULL
            );
        """)
        conn.commit()
        conn.close()

    def run_e2e_batch(self, batch_date: str) -> dict:
        t0 = datetime.now()
        self.init_schema()
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()

        print(f"🌟 [Month 2 Mission Engine] 기준일자 '{batch_date}' E2E 배치 파이프라인 가동")

        # 1. Dim User Upsert / SCD2
        cur.execute("SELECT COUNT(*) FROM dim_user_scd2 WHERE is_current = 1")
        if cur.fetchone()[0] == 0:
            cur.executescript(f"""
                INSERT INTO dim_user_scd2 (user_id, tier, city, effective_from, effective_to, is_current)
                VALUES ('U1', 'VIP', 'Seoul', '{batch_date}', '9999-12-31', 1),
                       ('U2', 'GOLD', 'Busan', '{batch_date}', '9999-12-31', 1);
            """)

        # 2. Fact Sales Incremental Upsert
        orders = [
            ("ORD-101", 1, 150000, batch_date),
            ("ORD-102", 2, 85000, batch_date)
        ]
        cur.executemany("""
            INSERT INTO fact_daily_sales (order_id, user_sk, amount, batch_date)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(order_id) DO UPDATE SET amount=excluded.amount;
        """, orders)

        # 3. Data Quality Gate
        cur.execute("SELECT COUNT(*) FROM fact_daily_sales WHERE amount <= 0")
        assert cur.fetchone()[0] == 0, "품질 검증 실패: 음수 금액 발견"

        # 4. Audit Log
        duration = int((datetime.now() - t0).total_seconds() * 1000)
        run_id = f"RUN-{batch_date.replace('-','')}-{int(t0.timestamp())}"
        cur.execute("INSERT INTO pipeline_audit_log VALUES (?, ?, 'SUCCESS', ?, ?)", (run_id, batch_date, len(orders), duration))

        conn.commit()
        conn.close()

        print(f"✅ [SUCCESS] 배치 실행 완료: {len(orders)}건 적재 (소요 시간: {duration}ms)")
        return {"run_id": run_id, "status": "SUCCESS", "records": len(orders)}
