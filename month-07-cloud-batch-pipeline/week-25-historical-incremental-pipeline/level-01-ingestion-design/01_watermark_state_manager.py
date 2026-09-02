#!/usr/bin/env python3
"""
Week 25 - Level 1 - 실습 01: Incremental Ingestion을 위한 High-Watermark State Store 관리 모듈
"""
import sqlite3
import datetime
from typing import Optional, Dict, Any

class WatermarkStateManager:
    """
    증분 데이터 파이프라인의 상태(State) 및 High-Watermark를 관리하는 클래스.
    RDBMS, DynamoDB, 또는 메타스토어에 워터마크를 원자적(Atomic)으로 기록합니다.
    """
    def __init__(self, db_path: str = ":memory:"):
        self.conn = sqlite3.connect(db_path)
        self._init_state_table()

    def _init_state_table(self):
        with self.conn:
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS pipeline_watermark_state (
                    pipeline_name TEXT PRIMARY KEY,
                    source_table TEXT NOT NULL,
                    target_table TEXT NOT NULL,
                    high_watermark TEXT NOT NULL,
                    last_execution_mode TEXT NOT NULL,
                    last_processed_records INTEGER DEFAULT 0,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)

    def get_high_watermark(self, pipeline_name: str) -> Optional[str]:
        cur = self.conn.cursor()
        cur.execute("SELECT high_watermark FROM pipeline_watermark_state WHERE pipeline_name = ?", (pipeline_name,))
        row = cur.fetchone()
        return row[0] if row else None

    def update_high_watermark(self, pipeline_name: str, source_table: str, target_table: str, 
                              new_watermark: str, mode: str, record_count: int):
        with self.conn:
            self.conn.execute("""
                INSERT INTO pipeline_watermark_state (
                    pipeline_name, source_table, target_table, high_watermark, last_execution_mode, last_processed_records, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(pipeline_name) DO UPDATE SET
                    high_watermark = excluded.high_watermark,
                    last_execution_mode = excluded.last_execution_mode,
                    last_processed_records = excluded.last_processed_records,
                    updated_at = CURRENT_TIMESTAMP
            """, (pipeline_name, source_table, target_table, new_watermark, mode, record_count))

    def reset_state(self, pipeline_name: str):
        with self.conn:
            self.conn.execute("DELETE FROM pipeline_watermark_state WHERE pipeline_name = ?", (pipeline_name,))

    def get_state_summary(self, pipeline_name: str) -> Optional[Dict[str, Any]]:
        cur = self.conn.cursor()
        cur.execute("""
            SELECT pipeline_name, source_table, target_table, high_watermark, last_execution_mode, last_processed_records, updated_at
            FROM pipeline_watermark_state WHERE pipeline_name = ?
        """, (pipeline_name,))
        row = cur.fetchone()
        if not row:
            return None
        return {
            "pipeline_name": row[0],
            "source_table": row[1],
            "target_table": row[2],
            "high_watermark": row[3],
            "last_execution_mode": row[4],
            "last_processed_records": row[5],
            "updated_at": row[6]
        }

    def close(self):
        self.conn.close()

def main():
    print("=" * 70)
    print("🚀 [Level 1-01] Watermark State Manager Test")
    print("=" * 70)
    manager = WatermarkStateManager(":memory:")
    
    # 1. 초기 상태 확인 (None)
    wm = manager.get_high_watermark("sales_batch_pipeline")
    print(f"1. 초기 워터마크 상태: {wm} (None 기대)")
    assert wm is None

    # 2. Historical 적재 후 워터마크 기록
    manager.update_high_watermark(
        pipeline_name="sales_batch_pipeline",
        source_table="s3_raw_sales",
        target_table="dw_fact_sales",
        new_watermark="2025-12-31 23:59:59",
        mode="HISTORICAL",
        record_count=50000
    )
    summary = manager.get_state_summary("sales_batch_pipeline")
    print(f"2. Historical 완료 후 상태: {summary}")
    assert summary["high_watermark"] == "2025-12-31 23:59:59"
    assert summary["last_execution_mode"] == "HISTORICAL"

    # 3. Incremental 적재 후 워터마크 전진 (Forwarding)
    manager.update_high_watermark(
        pipeline_name="sales_batch_pipeline",
        source_table="s3_raw_sales",
        target_table="dw_fact_sales",
        new_watermark="2026-01-01 23:59:59",
        mode="INCREMENTAL",
        record_count=1200
    )
    new_wm = manager.get_high_watermark("sales_batch_pipeline")
    print(f"3. Incremental 완료 후 워터마크: {new_wm}")
    assert new_wm == "2026-01-01 23:59:59"

    manager.close()
    print("✅ Level 1-01 워터마크 상태 관리 테스트 통과!")

if __name__ == "__main__":
    main()
