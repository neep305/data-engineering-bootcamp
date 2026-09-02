#!/usr/bin/env python3
"""
Week 08 - Level 1 - 실습 01: 원천 API/로그 데이터 수집 및 원시 스테이징 파일 저장
"""
import os
import json
from datetime import datetime

def extract_raw_daily_events(batch_date: str, output_dir: str = "staging_area") -> str:
    os.makedirs(output_dir, exist_ok=True)
    out_file = os.path.join(output_dir, f"raw_events_{batch_date.replace('-', '')}.jsonl")
    
    sample_records = [
        {"event_id": "EVT-1001", "user_id": "U-101", "event_type": "PURCHASE", "amount": 89000, "timestamp": f"{batch_date}T10:15:00"},
        {"event_id": "EVT-1002", "user_id": "U-102", "event_type": "VIEW", "amount": 0, "timestamp": f"{batch_date}T10:18:20"},
        {"event_id": "EVT-1003", "user_id": "U-101", "event_type": "PURCHASE", "amount": 145000, "timestamp": f"{batch_date}T11:40:00"},
        {"event_id": "EVT-1004", "user_id": "U-103", "event_type": "PURCHASE", "amount": -5000, "timestamp": f"{batch_date}T12:00:00"}, # 이상치
    ]

    with open(out_file, "w", encoding="utf-8") as f:
        for rec in sample_records:
            f.write(json.dumps(rec) + "\n")

    print(f"📥 [Raw Ingest] 원시 이벤트 {len(sample_records)}건 스테이징 파일 생성 완료: {out_file}")
    return out_file

def main():
    print("=" * 70)
    print("🚀 [Level 1-01] 원천 데이터 수집 및 스테이징 적재")
    print("=" * 70)
    extract_raw_daily_events("2026-08-30")
    print("🎉 Level 1 - 01 실습 완료!")

if __name__ == "__main__":
    main()
