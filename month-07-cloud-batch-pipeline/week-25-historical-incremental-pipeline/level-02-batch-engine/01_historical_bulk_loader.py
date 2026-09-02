#!/usr/bin/env python3
"""
Week 25 - Level 2 - 실습 01: Historical 대용량 과거 데이터 벌크 로더 (Historical Bulk Ingestion Engine)
"""
import json
import sqlite3
import hashlib
from typing import Dict, Any, Tuple

class HistoricalBulkLoader:
    """
    Cloud Storage에 저장된 대용량 Historical 데이터셋을 고속으로 벌크 적재하고,
    멱등성을 보장하는 파티션 관리 및 초기 베이스라인 상태를 확립하는 엔진입니다.
    """
    def __init__(self, db_conn: sqlite3.Connection):
        self.conn = db_conn
        self._init_target_schema()

    def _init_target_schema(self):
        with self.conn:
            # Target Data Warehouse 테이블 정의
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS dw_fact_transactions (
                    txn_id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    amount INTEGER NOT NULL,
                    currency TEXT NOT NULL,
                    status TEXT NOT NULL,
                    txn_timestamp TIMESTAMP NOT NULL,
                    updated_at TIMESTAMP NOT NULL,
                    _partition_date TEXT NOT NULL,
                    _ingestion_mode TEXT NOT NULL,
                    _ingested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            # 빠른 검색 및 파티션 스캔을 위한 인덱스
            self.conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_dw_fact_part_date 
                ON dw_fact_transactions(_partition_date);
            """)

    def load_historical_file(self, file_path: str, chunk_size: int = 500) -> Tuple[int, str, str]:
        """
        Historical 파일을 청크 단위로 읽어 트랜잭션 단위로 일괄 적재합니다.
        ON CONFLICT 절에서 target의 updated_at이 더 최신인 경우 덮어쓰지 않아 백필 시 멱등성을 보장합니다.
        반환값: (적재 행수, 최대 타임스탬프, 체크섬 해시)
        """
        cur = self.conn.cursor()
        total_loaded = 0
        max_timestamp = "1970-01-01 00:00:00"
        hasher = hashlib.sha256()

        batch = []
        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                rec = json.loads(line.strip())
                part_date = rec["txn_timestamp"][:10]
                if rec["updated_at"] > max_timestamp:
                    max_timestamp = rec["updated_at"]

                # 레코드 해시 누적 (무결성 검증용)
                hasher.update(f"{rec['txn_id']}_{rec['amount']}_{rec['status']}".encode())

                batch.append((
                    rec["txn_id"], rec["user_id"], rec["amount"], rec["currency"],
                    rec["status"], rec["txn_timestamp"], rec["updated_at"],
                    part_date, "HISTORICAL"
                ))

                if len(batch) >= chunk_size:
                    cur.executemany("""
                        INSERT INTO dw_fact_transactions (
                            txn_id, user_id, amount, currency, status,
                            txn_timestamp, updated_at, _partition_date, _ingestion_mode
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        ON CONFLICT(txn_id) DO UPDATE SET
                            user_id = excluded.user_id,
                            amount = excluded.amount,
                            currency = excluded.currency,
                            status = excluded.status,
                            txn_timestamp = excluded.txn_timestamp,
                            updated_at = excluded.updated_at,
                            _partition_date = excluded._partition_date,
                            _ingestion_mode = excluded._ingestion_mode
                        WHERE excluded.updated_at >= dw_fact_transactions.updated_at
                    """, batch)
                    total_loaded += len(batch)
                    batch.clear()

        if batch:
            cur.executemany("""
                INSERT INTO dw_fact_transactions (
                    txn_id, user_id, amount, currency, status,
                    txn_timestamp, updated_at, _partition_date, _ingestion_mode
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(txn_id) DO UPDATE SET
                    user_id = excluded.user_id,
                    amount = excluded.amount,
                    currency = excluded.currency,
                    status = excluded.status,
                    txn_timestamp = excluded.txn_timestamp,
                    updated_at = excluded.updated_at,
                    _partition_date = excluded._partition_date,
                    _ingestion_mode = excluded._ingestion_mode
                WHERE excluded.updated_at >= dw_fact_transactions.updated_at
            """, batch)
            total_loaded += len(batch)

        self.conn.commit()
        return total_loaded, max_timestamp, hasher.hexdigest()

def main():
    print("=" * 70)
    print("🚀 [Level 2-01] Historical Bulk Loader Test")
    print("=" * 70)
    
    import tempfile
    import os
    import sys
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../level-01-ingestion-design"))
    import importlib
    gen_mod = importlib.import_module("02_dataset_generator")
    generator = gen_mod.MockCloudDatasetGenerator(tempfile.gettempdir())
    hist_file = generator.generate_historical_dataset(1000)

    conn = sqlite3.connect(":memory:")
    loader = HistoricalBulkLoader(conn)
    loaded_count, max_ts, checksum = loader.load_historical_file(hist_file, chunk_size=200)

    print(f"✅ Historical 대용량 적재 완료:")
    print(f"   - 총 적재 건수: {loaded_count} 건")
    print(f"   - 최대 워터마크 기준 시점: {max_ts}")
    print(f"   - 데이터 무결성 체크섬: {checksum[:16]}...")

    assert loaded_count == 1000
    assert max_ts.startswith("2025")

    conn.close()
    print("🎉 Level 2-01 Historical Bulk Loader 검증 통과!")

if __name__ == "__main__":
    main()
