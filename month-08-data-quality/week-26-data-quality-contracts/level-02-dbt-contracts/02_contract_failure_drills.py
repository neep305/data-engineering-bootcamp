#!/usr/bin/env python3
"""
Week 26 - Level 2 - 실습 02: '깨지는 것을 확인하는' 실패 훈련(Failure Drills)

품질 장치는 '실패해야 할 때 실패하는지' 확인해야 믿을 수 있습니다.
각 훈련은 dbt var 로 문제를 주입하고, dbt 가 실제로 실패하는지 확인합니다.

  훈련 1 (break_contract=true)  : 마트 컬럼 타입이 DOUBLE → VARCHAR 로 바뀜  → 계약(contract)이 빌드 전에 거부
  훈련 2 (inject=bad_status)     : status='unknown' 행 추가 (타입은 정상)    → 계약은 통과, data test가 FAIL
  훈련 3 (inject=negative_amount): amount=-500 행 추가                      → check 제약조건이 INSERT 거부

마지막에 정상 빌드를 다시 실행해 DuckDB 상태를 원래대로 되돌립니다.
"""
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_DIR.parent))
from dq_common.dbt_runner import run_dbt  # noqa: E402

DRILLS = [
    {
        "name": "훈련 1 — 계약 위반 (컬럼 타입 변경)",
        "args": ["build", "--select", "fct_daily_revenue", "--vars", "{break_contract: true}"],
        "expect": "enforced contract that failed",
        "lesson": "계약은 '모양'을 지킵니다. 잘못된 테이블이 만들어지기 전에 빌드를 막습니다.",
    },
    {
        "name": "훈련 2 — 내용 오류 (허용되지 않은 status)",
        "args": ["build", "--select", "stg_orders+", "--exclude", "resource_type:seed", "--vars", "{inject: bad_status}"],
        "expect": "FAIL 1 accepted_values_stg_orders_status",
        "lesson": "계약은 '내용'을 보지 않습니다. 값의 의미는 data test(또는 pandera)가 책임집니다.",
    },
    {
        "name": "훈련 3 — 제약조건 위반 (음수 금액)",
        "args": ["build", "--select", "stg_orders+", "--exclude", "resource_type:seed", "--vars", "{inject: negative_amount}"],
        "expect": "CHECK constraint failed",
        "lesson": "DuckDB는 check 제약조건을 실제로 강제합니다. (Snowflake/BigQuery 등은 일부 제약을 강제하지 않으니 플랫폼별 확인 필요)",
    },
]


def main():
    print("=" * 70)
    print("🔥 [Level 2-02] 계약/테스트 실패 훈련")
    print("=" * 70)
    passed = 0
    for drill in DRILLS:
        print(f"\n▶ {drill['name']}")
        result = run_dbt(PROJECT_DIR, drill["args"], expect_success=False, quiet=True)
        evidence = [line.strip() for line in result.stdout.splitlines() if drill["expect"] in line]
        if evidence:
            passed += 1
            print(f"  ✅ 예상대로 실패함 → 근거: {evidence[0][:110]}")
        else:
            print(f"  ⚠️ 실패는 했지만 예상 메시지('{drill['expect']}')를 찾지 못했습니다:\n{result.stdout[-1500:]}")
        print(f"  💡 {drill['lesson']}")

    print("\n▶ 정상 상태로 복구")
    run_dbt(PROJECT_DIR, ["build", "--exclude", "resource_type:seed"], quiet=True)
    print("  ✅ 정상 빌드 완료")

    if passed != len(DRILLS):
        raise SystemExit(f"❌ 실패 훈련 {len(DRILLS)}개 중 {passed}개만 예상대로 동작했습니다.")
    print(f"\n🎉 Level 2 - 02 실습 완료! (실패 훈련 {passed}/{len(DRILLS)} 예상대로 동작)")


if __name__ == "__main__":
    main()
