#!/usr/bin/env python3
"""
Week 14 - Level 1 - 실습 02: PySpark DataFrame 기본 연산 (withColumn, when, filter)
"""
def simulate_dataframe_ops():
    print("=" * 75)
    print("🚀 [DataFrame Transformations] withColumn, when/otherwise 및 filter")
    print("=" * 75)

    raw_data = [
        {"user_id": "U1", "amount": 150000, "country": "KR"},
        {"user_id": "U2", "amount": 45000, "country": "US"},
        {"user_id": "U3", "amount": -100, "country": "KR"}, # 불량
        {"user_id": "U4", "amount": 800000, "country": "KR"}
    ]

    # 1. Filter: amount > 0
    cleaned = [row for row in raw_data if row["amount"] > 0]
    
    # 2. withColumn: vip_tier 파생 컬럼 생성 (when/otherwise)
    for row in cleaned:
        if row["amount"] >= 500000:
            row["tier"] = "PLATINUM"
        elif row["amount"] >= 100000:
            row["tier"] = "GOLD"
        else:
            row["tier"] = "SILVER"

    print("📊 [DataFrame Result] 변환 완료된 데이터:")
    print(f"{'User ID':<10} | {'Amount':<10} | {'Country':<10} | {'Tier':<10}")
    print("-" * 50)
    for r in cleaned:
        print(f"{r['user_id']:<10} | {r['amount']:<10} | {r['country']:<10} | {r['tier']:<10}")

def main():
    simulate_dataframe_ops()
    print("\n🎉 Level 1 - 02 실습 완료!")

if __name__ == "__main__":
    main()
