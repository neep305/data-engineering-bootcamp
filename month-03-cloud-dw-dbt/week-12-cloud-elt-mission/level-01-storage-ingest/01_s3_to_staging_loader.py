#!/usr/bin/env python3
"""
Week 12 - Level 1 - 실습 01: S3 데이터 레이크 파일 다운로드 및 Staging 테이블 고속 로더
"""
import sqlite3
import json
import os

def load_s3_parquet_to_staging(conn, s3_payload_path: str = "mock_s3_data.jsonl"):
    print(f"📥 [Storage Ingestion] S3 파일({s3_payload_path}) ➔ Staging DB 적재 시작")
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS stg_raw_transactions (
            txn_id TEXT PRIMARY KEY,
            user_id TEXT,
            amount INT,
            currency TEXT,
            country TEXT,
            txn_timestamp TIMESTAMP,
            _ingested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)

    # Mock S3 데이터 생성
    sample_records = [
        {"txn_id": "TX-901", "user_id": "U1", "amount": 89000, "currency": "KRW", "country": "KR", "txn_timestamp": "2026-08-30 10:00:00"},
        {"txn_id": "TX-902", "user_id": "U2", "amount": 150000, "currency": "KRW", "country": "KR", "txn_timestamp": "2026-08-30 11:30:00"},
        {"txn_id": "TX-903", "user_id": "U3", "amount": 45, "currency": "USD", "country": "US", "txn_timestamp": "2026-08-30 12:15:00"}
    ]

    for rec in sample_records:
        cur.execute("""
            INSERT OR REPLACE INTO stg_raw_transactions (txn_id, user_id, amount, currency, country, txn_timestamp)
            VALUES (:txn_id, :user_id, :amount, :currency, :country, :txn_timestamp)
        """, rec)

    conn.commit()
    cur.execute("SELECT COUNT(*) FROM stg_raw_transactions")
    print(f"✅ Staging 테이블 적재 완료: 총 {cur.fetchone()[0]}행")

def main():
    print("=" * 70)
    print("🚀 [Level 1-01] S3 to Staging Bulk Ingestion")
    print("=" * 70)
    conn = sqlite3.connect(":memory:")
    load_s3_parquet_to_staging(conn)
    conn.close()
    print("🎉 Level 1 - 01 실습 완료!")

if __name__ == "__main__":
    main()
