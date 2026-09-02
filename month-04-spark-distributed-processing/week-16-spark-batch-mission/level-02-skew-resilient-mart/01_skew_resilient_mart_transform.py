#!/usr/bin/env python3
"""
Week 16 - Level 2 - 실습 01: Broadcast Dimension Join 및 스큐 방어 분산 마트 변환
"""
from collections import defaultdict

def transform_skew_resilient_mart(events: list):
    print("=" * 75)
    print("🚀 [Spark Mart Transform] Broadcast Join & 스큐 방어 마트 생성")
    print("=" * 75)

    # 1. 소형 차원 테이블 (메모리 Broadcast 시뮬레이션)
    dim_user_tier = {
        "U101": {"tier": "VIP", "segment": "Loyal"},
        "U102": {"tier": "GOLD", "segment": "Growth"}
    }
    print(f"📦 [Broadcast Dimension] {len(dim_user_tier)}개 유저 차원 캐싱")

    # 2. Join & Aggregate
    user_mart = defaultdict(lambda: {"total_orders": 0, "total_spend_usd": 0.0, "tier": "UNKNOWN"})

    for ev in events:
        if ev["action"] == "PURCHASE":
            uid = ev["user_id"]
            user_mart[uid]["total_orders"] += 1
            user_mart[uid]["total_spend_usd"] += ev["amount_usd"]
            if uid in dim_user_tier:
                user_mart[uid]["tier"] = dim_user_tier[uid]["tier"]

    print("\n📊 [User Segment Mart Result]:")
    print(f"{'User ID':<10} | {'Tier':<8} | {'Orders':<8} | {'Total Spend (USD)':<15}")
    print("-" * 50)
    for uid, data in user_mart.items():
        print(f"{uid:<10} | {data['tier']:<8} | {data['total_orders']:<8} | ${data['total_spend_usd']:<15,.2f}")

    return user_mart

def main():
    sample_events = [
        {"event_id": "E1", "user_id": "U101", "action": "PURCHASE", "amount_usd": 111.11, "country": "KR"},
        {"event_id": "E2", "user_id": "U102", "action": "PURCHASE", "amount_usd": 89.00, "country": "US"},
        {"event_id": "E3", "user_id": "U101", "action": "PURCHASE", "amount_usd": 65.00, "country": "KR"}
    ]
    transform_skew_resilient_mart(sample_events)
    print("\n🎉 Level 2 - 01 실습 완료!")

if __name__ == "__main__":
    main()
