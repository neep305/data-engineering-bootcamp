#!/usr/bin/env python3
"""
Week 25 - Level 3 - 실습 02: Data Quality Gate & Dead Letter Queue (DLQ) 격리 엔진
"""
import json
import sqlite3
from typing import Dict, Any, List, Tuple

class DataQualityGate:
    """
    원천 데이터셋이 타겟 DW에 적재되기 전 계약(Contract) 및 무결성을 검증하고,
    오염/위반 레코드를 DLQ 테이블로 안전하게 격리하는 품질 게이트입니다.
    """
    ALLOWED_CURRENCIES = {"KRW", "USD", "EUR", "JPY", "GBP"}

    def __init__(self, db_conn: sqlite3.Connection):
        self.conn = db_conn
        self._init_dlq_schema()

    def _init_dlq_schema(self):
        with self.conn:
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS dw_quarantine_dlq (
                    dlq_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    raw_payload TEXT NOT NULL,
                    violation_reason TEXT NOT NULL,
                    source_pipeline TEXT NOT NULL,
                    quarantined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)

    def validate_and_filter(self, raw_records: List[Dict[str, Any]], pipeline_name: str) -> Tuple[List[Dict[str, Any]], int]:
        """
        레코드 리스트를 검증하여 (정상 레코드 리스트, DLQ 격리 건수)를 반환합니다.
        """
        valid_records = []
        dlq_count = 0
        cur = self.conn.cursor()

        for rec in raw_records:
            reasons = []

            # Rule 1: PK 존재 여부
            if not rec.get("txn_id") or str(rec.get("txn_id")).strip() == "":
                reasons.append("MISSING_PRIMARY_KEY")

            # Rule 2: Amount 양수 제약
            amount = rec.get("amount")
            if amount is None or not isinstance(amount, (int, float)) or amount <= 0:
                reasons.append("INVALID_AMOUNT_NON_POSITIVE")

            # Rule 3: 통화 코드 Enum 제약
            currency = rec.get("currency")
            if currency not in self.ALLOWED_CURRENCIES:
                reasons.append(f"UNSUPPORTED_CURRENCY_{currency}")

            # Rule 4: 필수 타임스탬프 필드 존재
            if not rec.get("txn_timestamp") or not rec.get("updated_at"):
                reasons.append("MISSING_TIMESTAMP_FIELDS")

            if reasons:
                # DLQ 테이블에 격리 적재
                cur.execute("""
                    INSERT INTO dw_quarantine_dlq (raw_payload, violation_reason, source_pipeline)
                    VALUES (?, ?, ?)
                """, (json.dumps(rec, ensure_ascii=False), "; ".join(reasons), pipeline_name))
                dlq_count += 1
            else:
                valid_records.append(rec)

        self.conn.commit()
        return valid_records, dlq_count

def main():
    print("=" * 70)
    print("🚀 [Level 3-02] Data Quality Gate & DLQ Isolation Test")
    print("=" * 70)
    conn = sqlite3.connect(":memory:")
    gate = DataQualityGate(conn)

    sample_batch = [
        {"txn_id": "TX-OK-1", "user_id": "U1", "amount": 50000, "currency": "KRW", "status": "COMPLETED", "txn_timestamp": "2026-01-01 10:00:00", "updated_at": "2026-01-01 10:00:00"},
        {"user_id": "U2", "amount": 10000, "currency": "KRW", "status": "COMPLETED", "txn_timestamp": "2026-01-01 10:00:00", "updated_at": "2026-01-01 10:00:00"}, # PK 누락
        {"txn_id": "TX-BAD-2", "user_id": "U3", "amount": -5000, "currency": "USD", "status": "COMPLETED", "txn_timestamp": "2026-01-01 10:00:00", "updated_at": "2026-01-01 10:00:00"}, # 음수
        {"txn_id": "TX-BAD-3", "user_id": "U4", "amount": 3000, "currency": "DOGECOIN", "status": "COMPLETED", "txn_timestamp": "2026-01-01 10:00:00", "updated_at": "2026-01-01 10:00:00"} # 잘못된 통화
    ]

    valid, quarantined = gate.validate_and_filter(sample_batch, "unit_test_pipeline")
    print(f"✅ 검증 결과: 정상 건={len(valid)}건, DLQ 격리 건={quarantined}건")
    assert len(valid) == 1
    assert quarantined == 3

    cur = conn.cursor()
    cur.execute("SELECT dlq_id, violation_reason FROM dw_quarantine_dlq")
    rows = cur.fetchall()
    print("📋 DLQ 격리 사유 목록:")
    for r in rows:
        print(f"   - [DLQ #{r[0]}] {r[1]}")

    conn.close()
    print("🎉 Level 3-02 Data Quality Gate 검증 통과!")

if __name__ == "__main__":
    main()
