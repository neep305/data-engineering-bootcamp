#!/usr/bin/env python3
"""
Week 26 - Level 1 - 실습 02: 클래스 기반 계약(DataFrameModel)과 품질 리포트

실습 01의 스키마를 '클래스' 형태의 정식 계약으로 옮긴 것이 dq_common/orders_contract.py 입니다.
  - 타입 힌트로 컬럼 타입을 선언하고 (IDE 자동완성, 코드 리뷰에 유리)
  - @pa.dataframe_check 로 '통화 ↔ 국가' 같은 교차 컬럼 규칙을 표현하고
  - Config.strict / coerce 로 컬럼 집합과 타입 변환 정책을 고정합니다.

이 실습은 계약으로 불량 배치를 검증한 뒤, failure_cases 를
  (1) 규칙별 실패 건수  (2) 불량 행 목록 + 사유
두 가지 리포트로 요약합니다 (요약 함수: dq_common/failure_report.py). 이 '행 단위 사유'가 Level 3 격리(Quarantine)의 입력이 됩니다.
"""
import sys
from pathlib import Path

import pandera.errors as pa_errors

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dq_common.failure_report import summarize_failures  # noqa: E402
from dq_common.orders_contract import OrdersContract, read_batch  # noqa: E402
from dq_common.paths import CLEAN_BATCH, DIRTY_BATCH  # noqa: E402


def main():
    print("=" * 70)
    print("📜 [Level 1-02] DataFrameModel 계약 + 품질 리포트")
    print("=" * 70)

    clean = OrdersContract.validate(read_batch(CLEAN_BATCH), lazy=True)
    print(f"\n✅ 정상 배치 통과: {len(clean)}행 — 변환된 타입:")
    print("   " + ", ".join(f"{c}={t}" for c, t in clean.dtypes.astype(str).items()))

    dirty = read_batch(DIRTY_BATCH)
    try:
        OrdersContract.validate(dirty, lazy=True)
    except pa_errors.SchemaErrors as err:
        by_rule, by_row = summarize_failures(err.failure_cases)
        print(f"\n❌ 불량 배치: 전체 {len(dirty)}행 중 {len(by_row)}행이 계약 위반")
        print("\n[리포트 1] 규칙별 실패 건수")
        print("   " + by_rule.to_string(index=False).replace("\n", "\n   "))
        print("\n[리포트 2] 불량 행 + 사유 (→ Level 3 격리 테이블의 dq_reasons 컬럼)")
        detail = dirty.loc[by_row["index"].astype(int), ["order_id", "customer_id", "amount", "currency", "status"]]
        detail = detail.assign(dq_reasons=by_row["dq_reasons"].values)
        print("   " + detail.to_string().replace("\n", "\n   "))

    print("\n💡 생각해 볼 점: 중복된 order_id 두 행은 '둘 다' 불량으로 잡힙니다. 어느 쪽이 맞는지")
    print("   파이프라인은 알 수 없으므로, 둘 다 격리하고 사람이 판단하게 하는 것이 안전합니다.")
    print("\n🎉 Level 1 - 02 실습 완료!")


if __name__ == "__main__":
    main()
