#!/usr/bin/env python3
"""
Week 24 - Level 2 - 실습 01: Bronze ➔ Silver 레이어 정제 (Curation & Typing)
"""
def curate_bronze_to_silver(bronze_records: list) -> list:
    print("=" * 75)
    print("🥉➔🥈 [Medallion Curation] Bronze 원천 로그 ➔ Silver 정제 테이블 변환")
    print("=" * 75)

    silver_records = []
    quarantined = 0

    for r in bronze_records:
        try:
            amt = float(r.get("amount", 0))
            if amt < 0 or not r.get("user_id"):
                quarantined += 1
                continue
            
            silver_row = {
                "event_id": str(r["event_id"]),
                "user_id": str(r["user_id"]),
                "event_type": str(r["event_type"]).upper(),
                "amount_krw": int(amt),
                "is_refund": 1 if r["event_type"] == "REFUND" else 0,
                "event_date": r["event_time"][:10]
            }
            silver_records.append(silver_row)
        except Exception:
            quarantined += 1

    print(f"✅ 정제 완료: Silver {len(silver_records)}건 생성 (불량 {quarantined}건 격리)")
    return silver_records

def main():
    raw_bronze = [
        {"event_id": "B1", "user_id": "U1", "event_type": "PAYMENT", "amount": "50000", "event_time": "2026-08-30T10:00:00"},
        {"event_id": "B2", "user_id": None, "event_type": "PAYMENT", "amount": "30000", "event_time": "2026-08-30T10:05:00"}, # 불량
        {"event_id": "B3", "user_id": "U1", "event_type": "PAYMENT", "amount": "70000", "event_time": "2026-08-30T11:00:00"}
    ]
    curate_bronze_to_silver(raw_bronze)
    print("\n🎉 Level 2 - 01 실습 완료!")

if __name__ == "__main__":
    main()
