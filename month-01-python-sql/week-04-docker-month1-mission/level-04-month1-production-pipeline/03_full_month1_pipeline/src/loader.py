"""
PostgreSQL 데이터 웨어하우스 적재 및 감사 로그 모듈
"""
import os
import psycopg2
from typing import List
from src.transformer import AssetPriceRecord

class DwLoader:
    def __init__(self):
        self.host = os.getenv("DB_HOST", "dw_postgres")
        self.port = int(os.getenv("DB_PORT", "5432"))
        self.dbname = os.getenv("POSTGRES_DB", "crypto_dw")
        self.user = os.getenv("POSTGRES_USER", "de_bootcamp_user")
        self.password = os.getenv("POSTGRES_PASSWORD", "super_secret_pw123!")

    def get_connection(self):
        return psycopg2.connect(
            host=self.host,
            port=self.port,
            dbname=self.dbname,
            user=self.user,
            password=self.password
        )

    def upsert_records(self, records: List[AssetPriceRecord]) -> int:
        if not records:
            return 0

        conn = self.get_connection()
        cur = conn.cursor()

        upsert_query = """
            INSERT INTO mart_asset_daily_prices (
                asset_id, symbol, asset_name, price_usd, market_cap_usd, 
                volume_24h_usd, change_pct_24h, batch_date, ingested_at
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
            ON CONFLICT (symbol, batch_date) DO UPDATE SET
                price_usd = EXCLUDED.price_usd,
                market_cap_usd = EXCLUDED.market_cap_usd,
                volume_24h_usd = EXCLUDED.volume_24h_usd,
                change_pct_24h = EXCLUDED.change_pct_24h,
                ingested_at = CURRENT_TIMESTAMP;
        """

        data_tuples = [
            (
                r.asset_id, r.symbol, r.asset_name, r.price_usd,
                r.market_cap_usd, r.volume_24h_usd, r.change_pct_24h, r.batch_date
            )
            for r in records
        ]

        cur.executemany(upsert_query, data_tuples)
        conn.commit()
        upserted_count = len(records)

        cur.close()
        conn.close()
        print(f"💾 [Loader] PostgreSQL DW 적재 완료 (총 {upserted_count}건 UPSERT)")
        return upserted_count

    def log_audit(self, run_id: str, batch_date: str, status: str, total_fetched: int, 
                  valid_records: int, upserted_records: int, duration_ms: int, executed_by: str):
        conn = self.get_connection()
        cur = conn.cursor()

        audit_query = """
            INSERT INTO pipeline_execution_audit (
                run_id, pipeline_name, batch_date, status, total_fetched, 
                valid_records, upserted_records, duration_ms, executed_by
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s);
        """

        cur.execute(audit_query, (
            run_id, "CryptoMarketETL", batch_date, status, 
            total_fetched, valid_records, upserted_records, duration_ms, executed_by
        ))
        conn.commit()
        cur.close()
        conn.close()
        print(f"📜 [Audit] 파이프라인 실행 감사 로그 기록 완료 (Run ID: {run_id})")
