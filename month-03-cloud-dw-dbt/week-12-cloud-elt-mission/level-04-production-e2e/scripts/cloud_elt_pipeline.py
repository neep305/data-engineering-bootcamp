"""
Month 3 Cloud ELT Enterprise Master Pipeline
"""
import sqlite3
from datetime import datetime

class CloudELTPipeline:
    def __init__(self, db_path: str = "cloud_dw.db"):
        self.db_path = db_path

    def run_e2e_elt(self):
        t0 = datetime.now()
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()

        print("🌟 [Month 3 Cloud ELT Mission] E2E 파이프라인 가동")

        # 1. Extract & Load to Staging (EL)
        print("  1️⃣ [Extract & Load] Cloud Storage ➔ Staging 테이블 벌크 적재...")
        cur.executescript("""
            CREATE TABLE IF NOT EXISTS stg_transactions (
                txn_id TEXT PRIMARY KEY,
                user_id TEXT,
                amount INT,
                currency TEXT,
                country TEXT,
                txn_timestamp TIMESTAMP
            );
            INSERT OR REPLACE INTO stg_transactions VALUES 
                ('TX-101', 'U1', 135000, 'KRW', 'KR', '2026-08-30 10:00:00'),
                ('TX-102', 'U2', 270000, 'KRW', 'KR', '2026-08-30 11:30:00'),
                ('TX-103', 'U3', 100, 'USD', 'US', '2026-08-30 14:15:00');
        """)

        # 2. Transform via dbt Model Simulation (T)
        print("  2️⃣ [Transform] dbt 마트 모델 fct_daily_country_revenue 빌드...")
        cur.executescript("""
            CREATE VIEW IF NOT EXISTS stg_sales_cleaned AS
            SELECT 
                txn_id, user_id, country,
                CASE WHEN currency = 'KRW' THEN amount / 1350.0 ELSE amount END AS amount_usd,
                DATE(txn_timestamp) AS sale_date
            FROM stg_transactions;

            CREATE TABLE IF NOT EXISTS fct_daily_country_revenue AS
            SELECT 
                sale_date, country,
                COUNT(txn_id) AS total_orders,
                ROUND(SUM(amount_usd), 2) AS total_revenue_usd
            FROM stg_sales_cleaned
            GROUP BY sale_date, country;
        """)

        # 3. Observability & Quality Assertion
        print("  3️⃣ [Observability] Data Freshness & Quality Gateway 검사...")
        cur.execute("SELECT COUNT(*) FROM fct_daily_country_revenue WHERE total_revenue_usd <= 0")
        assert cur.fetchone()[0] == 0, "품질 검증 실패: 음수 매출 발견"

        conn.commit()
        conn.close()

        duration_ms = int((datetime.now() - t0).total_seconds() * 1000)
        print(f"✅ [SUCCESS] Cloud ELT 파이프라인 완료 (소요 시간: {duration_ms}ms)")
        return {"status": "SUCCESS", "duration_ms": duration_ms}
