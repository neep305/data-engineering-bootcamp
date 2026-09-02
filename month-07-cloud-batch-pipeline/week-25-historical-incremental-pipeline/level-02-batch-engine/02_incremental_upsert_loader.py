#!/usr/bin/env python3
"""
Week 25 - Level 2 - 실습 02: Incremental Delta 로더 및 Upsert/Merge 엔진 (Incremental Upsert Loader)
"""
import json
import sqlite3
from typing import Dict, Any, Tuple

class IncrementalUpsertLoader:
    """
    High-Watermark 기반으로 최신 변경분 및 지연 도착 데이터를 감지하여,
    클라우드 DW의 타겟 테이블에 원자적 MERGE/UPSERT를 수행하는 증분 적재 엔진입니다.
    """
    def __init__(self, db_conn: sqlite3.Connection):
        self.conn = db_conn

    def load_incremental_file(self, file_path: str, current_watermark: str) -> Dict[str, Any]:
        """
        증분 파일을 처리하여 신규 삽입(INSERT), 기존 변경(UPDATE), 지연 데이터(Late-Arriving)를 분류 적재합니다.
        """
        cur = self.conn.cursor()
        inserted_count = 0
        updated_count = 0
        late_arriving_count = 0
        skipped_count = 0
        max_updated_at = current_watermark

        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                rec = json.loads(line.strip())
                txn_id = rec["txn_id"]
                user_id = rec["user_id"]
                amount = rec["amount"]
                currency = rec["currency"]
                status = rec["status"]
                txn_timestamp = rec["txn_timestamp"]
                updated_at = rec["updated_at"]
                part_date = txn_timestamp[:10]

                # 지연 데이터 여부 판별 (이벤트 발생 시점 또는 수정 시점이 현재 워터마크 이하인 경우)
                is_late = False
                if current_watermark and (txn_timestamp <= current_watermark or updated_at <= current_watermark):
                    is_late = True
                    late_arriving_count += 1

                # 기존 레코드 조회
                cur.execute("SELECT updated_at, status FROM dw_fact_transactions WHERE txn_id = ?", (txn_id,))
                existing = cur.fetchone()

                if existing is None:
                    # 신규 레코드 (INSERT)
                    mode_label = "INCREMENTAL_LATE_INSERT" if is_late else "INCREMENTAL_INSERT"
                    cur.execute("""
                        INSERT INTO dw_fact_transactions (
                            txn_id, user_id, amount, currency, status,
                            txn_timestamp, updated_at, _partition_date, _ingestion_mode
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (txn_id, user_id, amount, currency, status, txn_timestamp, updated_at, part_date, mode_label))
                    inserted_count += 1
                else:
                    existing_updated_at, existing_status = existing
                    if updated_at > existing_updated_at:
                        # 더 최신 상태인 경우에만 UPDATE (MERGE)
                        cur.execute("""
                            UPDATE dw_fact_transactions
                            SET amount = ?, currency = ?, status = ?, updated_at = ?, _ingestion_mode = ?
                            WHERE txn_id = ?
                        """, (amount, currency, status, updated_at, "INCREMENTAL_UPDATE", txn_id))
                        updated_count += 1
                    else:
                        # 과거 버전이 뒤늦게 유입된 경우 무시 (Out-of-order Stale Data)
                        skipped_count += 1

                # 신규 워터마크 후보 갱신 (워터마크는 과거로 후퇴하지 않음)
                if not current_watermark or updated_at > max_updated_at:
                    max_updated_at = updated_at

        self.conn.commit()

        return {
            "inserted_count": inserted_count,
            "updated_count": updated_count,
            "late_arriving_count": late_arriving_count,
            "skipped_count": skipped_count,
            "new_watermark": max_updated_at
        }

def main():
    print("=" * 70)
    print("🚀 [Level 2-02] Incremental Upsert Loader Test")
    print("=" * 70)
    import tempfile
    import os
    import sys
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../level-01-ingestion-design"))
    import importlib
    gen_mod = importlib.import_module("02_dataset_generator")
    bulk_mod = importlib.import_module("01_historical_bulk_loader")

    generator = gen_mod.MockCloudDatasetGenerator(tempfile.gettempdir())
    hist_file = generator.generate_historical_dataset(100)
    inc_file = generator.generate_incremental_day1_dataset(50)

    conn = sqlite3.connect(":memory:")
    # 1. Historical 적재
    bulk_loader = bulk_mod.HistoricalBulkLoader(conn)
    _, hist_watermark, _ = bulk_loader.load_historical_file(hist_file)

    # 2. Incremental 적재
    inc_loader = IncrementalUpsertLoader(conn)
    result = inc_loader.load_incremental_file(inc_file, hist_watermark)

    print(f"✅ Incremental 결과:")
    print(f"   - 신규 인서트 건수: {result['inserted_count']}")
    print(f"   - 상태 업데이트(MERGE) 건수: {result['updated_count']}")
    print(f"   - 신규 High-Watermark: {result['new_watermark']}")

    assert result["inserted_count"] > 0
    assert result["updated_count"] > 0
    assert result["new_watermark"] > hist_watermark

    conn.close()
    print("🎉 Level 2-02 Incremental Upsert Loader 검증 통과!")

if __name__ == "__main__":
    main()
