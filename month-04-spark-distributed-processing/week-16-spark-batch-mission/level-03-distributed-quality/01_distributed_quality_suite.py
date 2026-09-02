#!/usr/bin/env python3
"""
Week 16 - Level 3 - 실습 01: 분산 데이터 품질 검증 스위트 (PyDeequ/Great Expectations Style)
"""
def run_distributed_quality_suite(dataset: list):
    print("=" * 75)
    print("🛡️ [Distributed Data Quality] 대규모 분산 데이터셋 제약 조건 검증")
    print("=" * 75)

    total_rows = len(dataset)
    null_user_ids = sum(1 for r in dataset if not r.get("user_id"))
    negative_amounts = sum(1 for r in dataset if r.get("amount_usd", 0) < 0)

    print(f"📊 총 검증 대상: {total_rows:,} 행")

    # 1. Completeness Check (isComplete('user_id'))
    assert null_user_ids == 0, f"결측치 감지: {null_user_ids}건"
    print("  ✅ [PASS] user_id 무결성 검증 (Completeness 100%)")

    # 2. Non-negative Check (isNonNegative('amount_usd'))
    assert negative_amounts == 0, f"음수 금액 감지: {negative_amounts}건"
    print("  ✅ [PASS] amount_usd 양수 범위 검증 (NonNegative 100%)")

    print("🎉 분산 데이터 품질 검증 전체 통과!")
    return True

def main():
    test_data = [
        {"user_id": "U1", "amount_usd": 150.0},
        {"user_id": "U2", "amount_usd": 80.0}
    ]
    run_distributed_quality_suite(test_data)
    print("\n🎉 Level 3 - 01 실습 완료!")

if __name__ == "__main__":
    main()
