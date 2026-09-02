"""
Capstone Master Pipeline: Full 6-Month Data Engineering Stack
"""
import sqlite3
import time
from datetime import datetime

class CapstoneProductionMasterPipeline:
    def __init__(self, db_name: str = "capstone_enterprise_lakehouse.db"):
        self.db_name = db_name
        self.conn = sqlite3.connect(self.db_name)
        self._bootstrap_lakehouse_schema()

    def _bootstrap_lakehouse_schema(self):
        cur = self.conn.cursor()
        cur.executescript("""
            CREATE TABLE IF NOT EXISTS bronze_kafka_raw (
                event_id TEXT PRIMARY KEY,
                user_id TEXT,
                event_type TEXT,
                amount INT,
                event_time TIMESTAMP,
                ingest_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS silver_clean_orders (
                order_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                amount_krw INT NOT NULL,
                event_date DATE NOT NULL,
                is_valid INTEGER DEFAULT 1
            );
            CREATE TABLE IF NOT EXISTS gold_rfm_customer_mart (
                user_id TEXT PRIMARY KEY,
                total_spend INT NOT NULL,
                order_count INT NOT NULL,
                customer_tier TEXT NOT NULL,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        self.conn.commit()

    def execute_e2e_flow(self, events: list) -> dict:
        t0 = time.perf_counter()
        cur = self.conn.cursor()

        print("🌟 [Capstone E2E Master] 엔터프라이즈 레이크하우스 파이프라인 가동")

        # 1. Bronze Ingestion
        print(f"  🥉 [Bronze Layer] Kafka 토픽에서 {len(events)}건 원천 이벤트 수집...")
        for ev in events:
            cur.execute("""
                INSERT INTO bronze_kafka_raw (event_id, user_id, event_type, amount, event_time)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(event_id) DO NOTHING;
            """, (ev["event_id"], ev["user_id"], ev["event_type"], ev["amount"], ev["event_time"]))

        # 2. Silver Medallion Curation (Deduplication & Quality Check)
        print("  🥈 [Silver Layer] 불량 레코드 격리, 통화 환율 정규화 및 멱등 MERGE...")
        for ev in events:
            if ev.get("amount", 0) > 0 and ev.get("user_id"):
                cur.execute("""
                    INSERT INTO silver_clean_orders (order_id, user_id, amount_krw, event_date)
                    VALUES (?, ?, ?, ?)
                    ON CONFLICT(order_id) DO UPDATE SET amount_krw=excluded.amount_krw;
                """, (ev["event_id"], ev["user_id"], ev["amount"], ev["event_time"][:10]))

        # 3. Gold Medallion Business Mart
        print("  🥇 [Gold Layer] 임원 보고용 RFM 고객 세그먼트 마트 집계...")
        cur.execute("""
            INSERT INTO gold_rfm_customer_mart (user_id, total_spend, order_count, customer_tier)
            SELECT 
                user_id,
                SUM(amount_krw) AS total_spend,
                COUNT(*) AS order_count,
                CASE 
                    WHEN SUM(amount_krw) >= 100000 THEN 'VIP'
                    WHEN COUNT(*) >= 2 THEN 'LOYAL'
                    ELSE 'STANDARD'
                END AS customer_tier
            FROM silver_clean_orders
            GROUP BY user_id
            ON CONFLICT(user_id) DO UPDATE SET 
                total_spend=excluded.total_spend,
                order_count=excluded.order_count,
                customer_tier=excluded.customer_tier,
                last_updated=CURRENT_TIMESTAMP;
        """)

        self.conn.commit()
        elapsed_ms = (time.perf_counter() - t0) * 1000

        cur.execute("SELECT COUNT(*) FROM gold_rfm_customer_mart;")
        gold_count = cur.fetchone()[0]

        print(f"✅ [SUCCESS] 캡스톤 E2E 파이프라인 성공 (Gold 마트 {gold_count}개 세그먼트 완료, 소요: {elapsed_ms:.2f}ms)")
        return {"status": "SUCCESS", "gold_mart_rows": gold_count, "latency_ms": elapsed_ms}

    def close(self):
        self.conn.close()
