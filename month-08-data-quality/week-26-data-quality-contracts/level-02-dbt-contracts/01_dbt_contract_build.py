#!/usr/bin/env python3
"""
Week 26 - Level 2 - 실습 01: dbt 모델 계약(Model Contract) + 테스트 빌드 (REAL dbt CLI)

dbt build 한 번으로 아래 세 종류의 검증이 '의존성 순서대로' 실행됩니다.
  1) unit test  : stg_orders 의 환율 환산 '로직' 검증 (고정 입력 → 기대 출력)
  2) contract   : fct_orders / fct_daily_revenue 의 컬럼 이름·타입·제약조건을 빌드 '전에' 확인
  3) data test  : unique / not_null / accepted_values 로 실제 데이터 '내용' 검증 (빌드 '후')
"""
import sys
from pathlib import Path

import duckdb

PROJECT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_DIR.parent))
from dq_common.dbt_runner import run_dbt  # noqa: E402

DUCKDB_PATH = PROJECT_DIR / "week26_l2.duckdb"


def show_table(table: str) -> None:
    con = duckdb.connect(str(DUCKDB_PATH), read_only=True)
    try:
        df = con.execute(f"SELECT * FROM {table} ORDER BY 1, 2").df()
        types = con.execute(
            "SELECT column_name, data_type FROM information_schema.columns WHERE table_name = ? ORDER BY ordinal_position",
            [table],
        ).fetchall()
    finally:
        con.close()
    print(f"\n📊 {table} ({len(df)}행) — 계약된 타입: " + ", ".join(f"{c}:{t}" for c, t in types))
    print("   " + df.to_string(index=False).replace("\n", "\n   "))


def main():
    print("=" * 70)
    print("📐 [Level 2-01] dbt 계약 + unit/data test 빌드")
    print("=" * 70)
    run_dbt(PROJECT_DIR, ["seed", "--full-refresh"], quiet=True)
    result = run_dbt(PROJECT_DIR, ["build", "--exclude", "resource_type:seed"], quiet=True)
    summary = [line for line in result.stdout.splitlines() if "Done." in line]
    print("  ✅ " + (summary[-1].split("Done.")[-1].strip() if summary else "dbt build 성공"))
    show_table("fct_daily_revenue")
    print("\n🎉 Level 2 - 01 실습 완료!")


if __name__ == "__main__":
    main()
