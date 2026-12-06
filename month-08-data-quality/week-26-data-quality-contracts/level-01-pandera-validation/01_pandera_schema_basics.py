#!/usr/bin/env python3
"""
Week 26 - Level 1 - 실습 01: pandera로 첫 번째 데이터 계약 만들기

Week 08 Level 3에서는 SQL + assert로 품질 규칙을 직접 작성했습니다.
  - 규칙이 늘어날수록 코드가 길어지고
  - 첫 번째 실패에서 멈춰서 '전체 불량 현황'을 볼 수 없었습니다.

pandera는 규칙을 '스키마(선언)'로 표현하고, lazy=True 옵션으로 모든 실패를 한 번에 모아 줍니다.
이 실습에서는 컬럼 3개짜리 작은 스키마부터 시작해 하나씩 규칙을 추가합니다.
"""
import sys
from pathlib import Path

import pandas as pd
import pandera.pandas as pa
import pandera.errors as pa_errors

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dq_common.orders_contract import read_batch  # noqa: E402
from dq_common.paths import CLEAN_BATCH, DIRTY_BATCH  # noqa: E402


# ── STEP 1. 객체(Object) 방식 스키마: 컬럼 → 타입 + 체크 ────────────────────────
step1_schema = pa.DataFrameSchema(
    {
        "order_id": pa.Column(str),
        "amount": pa.Column(float, coerce=True),   # 문자열 "22000" → 22000.0 으로 변환
        "currency": pa.Column(str),
    }
)

# ── STEP 2. 체크(Check) 추가: 값의 범위, 허용 목록, 정규식, 유일성 ──────────────
step2_schema = pa.DataFrameSchema(
    {
        "order_id": pa.Column(str, pa.Check.str_matches(r"^ORD-\d{5}$"), unique=True),
        "amount": pa.Column(float, pa.Check.gt(0), coerce=True),
        "currency": pa.Column(str, pa.Check.isin(["KRW", "USD", "JPY"])),
    }
)


def validate_and_report(schema: pa.DataFrameSchema, df: pd.DataFrame, title: str) -> None:
    print(f"\n▶ {title}")
    try:
        # lazy=True: 첫 실패에서 멈추지 않고 모든 실패를 모아서 SchemaErrors로 던진다
        schema.validate(df, lazy=True)
        print(f"  ✅ 통과 ({len(df)}행)")
    except pa_errors.SchemaErrors as err:
        fc = err.failure_cases[["column", "check", "failure_case", "index"]]
        print(f"  ❌ 실패 {len(fc)}건 — failure_cases 테이블:")
        print("    " + fc.sort_values("index").to_string(index=False).replace("\n", "\n    "))


def main():
    print("=" * 70)
    print("🧪 [Level 1-01] pandera 스키마 기초")
    print("=" * 70)

    cols = ["order_id", "amount", "currency"]
    clean = read_batch(CLEAN_BATCH)[cols]
    dirty = read_batch(DIRTY_BATCH)[cols]

    validate_and_report(step1_schema, clean, "STEP 1 스키마 × 정상 배치")
    validate_and_report(step1_schema, dirty, "STEP 1 스키마 × 불량 배치  (타입만 보면 문제를 못 찾음)")
    validate_and_report(step2_schema, dirty, "STEP 2 스키마 × 불량 배치  (체크 추가 후)")

    # ── 비교: lazy=False (기본값) 는 첫 번째 실패에서 즉시 멈춘다 ─────────────────
    print("\n▶ 비교: lazy=False 로 검증하면?")
    try:
        step2_schema.validate(dirty)
    except pa_errors.SchemaError as err:
        print(f"  ⛔ 첫 실패에서 중단: {str(err).splitlines()[0]}")
        print("     → 운영에서는 lazy=True로 '전체 불량 현황'을 남겨야 원인 분석이 빠릅니다.")

    print("\n🎉 Level 1 - 01 실습 완료!")


if __name__ == "__main__":
    main()
