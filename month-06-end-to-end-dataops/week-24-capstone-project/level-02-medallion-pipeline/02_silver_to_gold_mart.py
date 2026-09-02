#!/usr/bin/env python3
"""
Week 24 - Level 2 - 실습 02: Silver ➔ Gold 레이어 비즈니스 마트 집계 (Aggregation & Mart)
"""
from collections import defaultdict

def build_gold_business_mart(silver_records: list) -> list:
    print("=" * 75)
    print("🥈➔🥇 [Gold Aggregation] Silver 테이블 ➔ Gold Executive Business Mart")
    print("=" * 75)

    gold_user_mart = defaultdict(lambda: {"order_count": 0, "total_spend": 0, "last_date": ""})

    for r in silver_records:
        if r["event_type"] == "PAYMENT":
            uid = r["user_id"]
            gold_user_mart[uid]["order_count"] += 1
            gold_user_mart[uid]["total_spend"] += r["amount_krw"]
            gold_user_mart[uid]["last_date"] = max(gold_user_mart[uid]["last_date"], r["event_date"])

    gold_output = []
    print("\n📊 [Gold Customer Analytics Mart]:")
    print(f"{'User ID':<10} | {'Orders':<8} | {'Total Spend (KRW)':<18} | {'Tier':<10}")
    print("-" * 55)

    for uid, d in gold_user_mart.items():
        tier = "VIP" if d["total_spend"] >= 100000 else "STANDARD"
        row = {"user_id": uid, "orders": d["order_count"], "total_spend": d["total_spend"], "tier": tier}
        gold_output.append(row)
        print(f"{uid:<10} | {d['order_count']:<8} | {d['total_spend']:<18,} | {tier:<10}")

    return gold_output

def main():
    sample_silver = [
        {"user_id": "U1", "event_type": "PAYMENT", "amount_krw": 50000, "event_date": "2026-08-30"},
        {"user_id": "U1", "event_type": "PAYMENT", "amount_krw": 70000, "event_date": "2026-08-30"},
        {"user_id": "U2", "event_type": "PAYMENT", "amount_krw": 25000, "event_date": "2026-08-30"}
    ]
    build_gold_business_mart(sample_silver)
    print("\n🎉 Level 2 - 02 실습 완료!")

if __name__ == "__main__":
    main()
