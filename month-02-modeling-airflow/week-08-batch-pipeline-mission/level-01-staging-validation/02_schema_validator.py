#!/usr/bin/env python3
"""
Week 08 - Level 1 - 실습 02: 스테이징 데이터 스키마 유효성 검사 및 정제
"""
import os
import json

def validate_and_clean_staging_data(input_file: str) -> list:
    print(f"🧹 [Schema Validation] {input_file} 데이터 검증 시작...")
    valid_records = []
    invalid_count = 0

    if not os.path.exists(input_file):
        raise FileNotFoundError(f"파일을 찾을 수 없습니다: {input_file}")

    with open(input_file, "r", encoding="utf-8") as f:
        for line_num, line in enumerate(f, 1):
            if not line.strip(): continue
            try:
                row = json.loads(line)
                # 스키마 룰: event_id 필수, amount >= 0
                if not row.get("event_id") or not row.get("user_id"):
                    raise ValueError("필수 식별자 필드 누락")
                if float(row.get("amount", 0)) < 0:
                    raise ValueError(f"음수 결제 금액 감지: {row.get('amount')}")

                valid_records.append(row)
            except Exception as e:
                invalid_count += 1
                print(f"  ⚠️ [Line {line_num}] 무효 레코드 격리: {e}")

    print(f"✅ 검증 완료: 유효 데이터 {len(valid_records)}건, 격리된 불량 데이터 {invalid_count}건")
    return valid_records

def main():
    print("=" * 70)
    print("🚀 [Level 1-02] 스테이징 데이터 스키마 검증")
    print("=" * 70)
    target = "staging_area/raw_events_20260830.jsonl"
    if not os.path.exists(target):
        from importlib import import_module
        import sys
        sys.path.append(os.path.dirname(__file__))
        import_module("01_raw_data_ingest").extract_raw_daily_events("2026-08-30")

    validate_and_clean_staging_data(target)
    print("🎉 Level 1 - 02 실습 완료!")

if __name__ == "__main__":
    main()
