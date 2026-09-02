#!/usr/bin/env python3
"""
Week 08 - Level 1: 원천 수집 및 스키마 검증 통합 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    raw_ingest = __import__("01_raw_data_ingest")
    validator = __import__("02_schema_validator")

    out_file = raw_ingest.extract_raw_daily_events("2026-08-30")
    valid_data = validator.validate_and_clean_staging_data(out_file)
    print(f"\n📊 최종 파이프라인 전달 준비 완료: {len(valid_data)}건")
    print("🎉 Week 08 - Level 1 실습 완료!")

if __name__ == "__main__":
    main()
