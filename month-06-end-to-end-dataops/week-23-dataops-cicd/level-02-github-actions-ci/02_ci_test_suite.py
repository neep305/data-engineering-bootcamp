#!/usr/bin/env python3
"""
Week 23 - Level 2 - 실습 02: CI/CD 파이프라인 무결성 단위 테스트 스위트
"""
def test_currency_conversion():
    rate = 1350.0
    krw_amount = 135000
    usd_amount = krw_amount / rate
    assert usd_amount == 100.0, f"환율 변환 오류: {usd_amount}"
    print("  ✅ [PASS] test_currency_conversion")

def test_sql_syntax_compilation():
    sql = "SELECT user_id, SUM(amount) FROM fact_sales GROUP BY user_id;"
    assert "GROUP BY" in sql
    print("  ✅ [PASS] test_sql_syntax_compilation")

def main():
    print("=" * 75)
    print("🚀 [CI Test Suite] GitHub Actions 러너에서 실행되는 자동화 단위 테스트")
    print("=" * 75)

    test_currency_conversion()
    test_sql_syntax_compilation()

    print("\n🎉 모든 CI 검증 통과 (All Tests Passed) ➔ 배포 파이프라인 승인!")
    print("🎉 Level 2 - 02 실습 완료!")

if __name__ == "__main__":
    main()
