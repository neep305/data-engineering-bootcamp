#!/usr/bin/env python3
"""
Week 12 - Level 3 - 실습 02: 모던 데이터 관측성(Data Observability) 및 스키마 드리프트 감지
"""
def detect_schema_drift(expected_schema: dict, incoming_schema: dict):
    print("=" * 75)
    print("🛰️ [Data Observability] 스키마 드리프트(Schema Drift) 및 이상 컬럼 감지")
    print("=" * 75)

    expected_cols = set(expected_schema.keys())
    incoming_cols = set(incoming_schema.keys())

    missing_cols = expected_cols - incoming_cols
    new_cols = incoming_cols - expected_cols

    if missing_cols:
        print(f"  🚨 [CRITICAL DRIFT] 필수 컬럼 누락: {missing_cols}")
    if new_cols:
        print(f"  ✨ [NEW COLUMN] 신규 컬럼 감지: {new_cols}")

    type_mismatches = []
    for col in expected_cols.intersection(incoming_cols):
        if expected_schema[col] != incoming_schema[col]:
            type_mismatches.append(f"{col}: {expected_schema[col]} -> {incoming_schema[col]}")

    if type_mismatches:
        print(f"  ⚠️ [TYPE MISMATCH] 데이터 타입 불일치: {type_mismatches}")

    if not (missing_cols or type_mismatches):
        print("  🟢 [NORMAL] 스키마 무결성 일치 확인 완료")

def main():
    expected = {"txn_id": "VARCHAR", "amount": "NUMERIC", "user_id": "VARCHAR"}
    incoming_drifted = {"txn_id": "VARCHAR", "amount": "VARCHAR", "user_id": "VARCHAR", "discount_code": "VARCHAR"}

    detect_schema_drift(expected, incoming_drifted)
    print("\n🎉 Level 3 - 02 실습 완료!")

if __name__ == "__main__":
    main()
