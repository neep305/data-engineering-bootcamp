#!/usr/bin/env python3
"""
멱등적(Idempotent) UPSERT 적재 및 파이프라인 감사 로그(Audit Logging)
"""
import sys
import uuid
import sqlite3
from datetime import datetime

def run_upsert_job():
    run_id = f"RUN-{uuid.uuid4().hex[:8].upper()}"
    started_at = datetime.now()
    db_path = "pipeline_warehouse.db"
    
    print("=" * 65)
    print(f"🚀 [Idempotent Loader] 파이프라인 실행 시작 (Run ID: {run_id})")
    print("=" * 65)
    
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    # 1. 테이블 생성
    with open("schema.sql", "r") as f:
        cur.executescript(f.read())

    # 2. 배치 수집 데이터 (동일 symbol + trade_date 키가 들어왔을 때 가격이 갱신되는 시나리오)
    incoming_batch = [
        {"symbol": "BTC", "trade_date": "2026-08-30", "close_price": 68900.50, "volume_24h": 31000000000.0},
        {"symbol": "ETH", "trade_date": "2026-08-30", "close_price": 3540.20, "volume_24h": 15000000000.0},
        {"symbol": "SOL", "trade_date": "2026-08-30", "close_price": 148.90, "volume_24h": 4100000000.0},
    ]

    inserted_count = 0
    updated_count = 0

    # 3. 멱등적 UPSERT 쿼리 수행
    upsert_sql = """
        INSERT INTO asset_price_history (symbol, trade_date, close_price, volume_24h, updated_at)
        VALUES (:symbol, :trade_date, :close_price, :volume_24h, CURRENT_TIMESTAMP)
        ON CONFLICT(symbol, trade_date) DO UPDATE SET
            close_price = excluded.close_price,
            volume_24h = excluded.volume_24h,
            updated_at = CURRENT_TIMESTAMP;
    """

    for record in incoming_batch:
        cur.execute("SELECT 1 FROM asset_price_history WHERE symbol = ? AND trade_date = ?", 
                    (record["symbol"], record["trade_date"]))
        exists = cur.fetchone()
        
        cur.execute(upsert_sql, record)
        if exists:
            updated_count += 1
        else:
            inserted_count += 1

    ended_at = datetime.now()

    # 4. 감사 로그 기록 (Pipeline Audit Log)
    audit_sql = """
        INSERT INTO pipeline_audit_logs 
        (run_id, pipeline_name, status, total_records, inserted_records, updated_records, started_at, ended_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?);
    """
    cur.execute(audit_sql, (
        run_id, 
        "CryptoMarketPriceIngestion", 
        "SUCCESS", 
        len(incoming_batch), 
        inserted_count, 
        updated_count, 
        started_at.isoformat(), 
        ended_at.isoformat()
    ))

    conn.commit()

    print(f"📊 적재 처리 통계: 총 {len(incoming_batch)}건 (신규 적재: {inserted_count}건, 업데이트: {updated_count}건)")

    # 5. 최종 데이터베이스 조회 검증
    print("\n🔍 [검증 1] 최신 자산 시세 테이블 (asset_price_history):")
    for row in cur.execute("SELECT symbol, trade_date, close_price, volume_24h, updated_at FROM asset_price_history"):
        print(f"  • {row[0]} ({row[1]}): ${row[2]:,.2f} | Vol: ${row[3]:,.0f} | Updated: {row[4]}")

    print("\n📜 [검증 2] 파이프라인 감사 로그 (pipeline_audit_logs):")
    for row in cur.execute("SELECT run_id, pipeline_name, status, total_records, inserted_records, updated_records FROM pipeline_audit_logs ORDER BY ended_at DESC LIMIT 1"):
        print(f"  • Run: {row[0]} | Pipe: {row[1]} | Status: {row[2]} | Total: {row[3]} (Ins: {row[4]}, Upd: {row[5]})")

    cur.close()
    conn.close()
    print("\n🎉 Level 4 - 02 실습 완료!")

if __name__ == "__main__":
    run_upsert_job()
