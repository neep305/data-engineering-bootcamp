#!/usr/bin/env python3
"""
Week 24 - Level 2: Medallion Architecture 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    m1 = __import__("01_bronze_to_silver_curation")
    m2 = __import__("02_silver_to_gold_mart")

    raw_bronze = [
        {"event_id": "B1", "user_id": "U1", "event_type": "PAYMENT", "amount": "50000", "event_time": "2026-08-30T10:00:00"},
        {"event_id": "B2", "user_id": "U1", "event_type": "PAYMENT", "amount": "70000", "event_time": "2026-08-30T11:00:00"},
        {"event_id": "B3", "user_id": "U2", "event_type": "PAYMENT", "amount": "25000", "event_time": "2026-08-30T12:00:00"}
    ]

    silver = m1.curate_bronze_to_silver(raw_bronze)
    m2.build_gold_business_mart(silver)
    print("\n🎉 Week 24 - Level 2 실습 완료!")

if __name__ == "__main__":
    main()
