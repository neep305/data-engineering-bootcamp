#!/usr/bin/env python3
"""
Week 26 - Level 3 - 실습 03: 격리 데이터 재처리(Replay)

격리된 행 중에는 '고칠 수 있는' 것과 '사람이 판단해야 하는' 것이 섞여 있습니다.
  - 고칠 수 있음 : 'krw', ' usd ' 처럼 표기만 틀린 통화 → 규칙으로 정규화(remediation) 후 재검증
  - 판단 필요    : 중복 order_id, 음수 금액, 누락된 customer_id → open 상태로 남겨 담당자에게

재처리 원칙
  1. 고친 행도 '같은 계약'을 다시 통과해야만 orders_clean 으로 승격(promote)합니다.
  2. 이미 orders_clean 에 있는 order_id 와 겹치면 승격하지 않습니다 (중복 적재 방지).
  3. 승격된 행은 삭제하지 않고 review_status='replayed' 로 남겨 감사 추적(audit trail)을 유지합니다.
"""
import importlib
import sys
from datetime import datetime, timezone
from pathlib import Path

import duckdb
import pandas as pd

LEVEL_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(LEVEL_DIR))
sys.path.insert(0, str(LEVEL_DIR.parent))
router = importlib.import_module("01_quarantine_router")
from dq_common.orders_contract import ORDER_COLUMNS  # noqa: E402

# 자동 정규화 규칙: 안전하다고 '합의된' 수정만 넣습니다. (금액 부호를 바꾸는 식의 추측성 수정은 금지)
REMEDIATIONS = {
    "currency": lambda s: s.str.strip().str.upper(),
    "status": lambda s: s.str.strip().str.lower(),
}


def replay_batch(con: duckdb.DuckDBPyConnection, batch_id: str) -> tuple[int, int]:
    open_rows = con.execute(
        "SELECT * FROM orders_quarantine WHERE batch_id = ? AND review_status = 'open' "
        "AND dq_reasons NOT LIKE 'batch_rejected%' ORDER BY source_row",
        [batch_id],
    ).df()
    if open_rows.empty:
        return 0, 0

    candidate = open_rows[ORDER_COLUMNS].copy()
    for col, fix in REMEDIATIONS.items():
        candidate[col] = fix(candidate[col].astype("string"))
    candidate = candidate.astype(object).where(candidate.notna(), None)

    # 고친 행들만 모아 같은 계약으로 다시 라우팅 (여전히 불량이면 그대로 격리)
    result = router.route_batch(candidate.reset_index(drop=True), batch_id)
    existing = set(con.execute("SELECT order_id FROM orders_clean").df()["order_id"])
    promote = result.valid[~result.valid["order_id"].isin(existing)]

    now = datetime.now(timezone.utc).replace(tzinfo=None)
    con.execute("BEGIN")
    if len(promote):
        con.register("promote_df", promote[ORDER_COLUMNS].assign(batch_id=batch_id, loaded_at=now))
        con.execute("INSERT INTO orders_clean SELECT * FROM promote_df")
        con.unregister("promote_df")
        con.execute(
            "UPDATE orders_quarantine SET review_status = 'replayed', resolved_at = ? "
            "WHERE batch_id = ? AND review_status = 'open' AND order_id IN (SELECT unnest(?::VARCHAR[]))",
            [now, batch_id, promote["order_id"].tolist()],
        )
    con.execute("COMMIT")
    return len(promote), len(open_rows) - len(promote)


def main(db_path: Path = router.DEFAULT_DB):
    print("=" * 70)
    print("♻️  [Level 3-03] 격리 데이터 재처리 (Replay)")
    print("=" * 70)
    con = duckdb.connect(str(db_path))
    try:
        router.ensure_tables(con)
        if con.execute("SELECT count(*) FROM orders_quarantine").fetchone()[0] == 0:
            raise SystemExit("격리 데이터가 없습니다. 먼저 01_quarantine_router.py 를 실행하세요.")
        before = con.execute("SELECT count(*) FROM orders_clean").fetchone()[0]
        promoted, remaining = replay_batch(con, "2026-11-02")
        after = con.execute("SELECT count(*) FROM orders_clean").fetchone()[0]
        print(f"\n▶ 배치 2026-11-02: 승격 {promoted}행, 여전히 격리 {remaining}행")
        print(f"   orders_clean: {before}행 → {after}행")
        summary = con.execute("""
            SELECT review_status, order_id, currency, dq_reasons
            FROM orders_quarantine WHERE batch_id = '2026-11-02' ORDER BY review_status DESC, source_row""").df()
        print("\n📋 격리 테이블 상태 (replayed = 자동 정규화 후 재검증 통과)")
        print("   " + summary.to_string(index=False).replace("\n", "\n   "))
        again, _ = replay_batch(con, "2026-11-02")
        print(f"\n▶ 재처리를 한 번 더 실행 → 추가 승격 {again}행 (멱등성 확인)")
    finally:
        con.close()
    print("\n🎉 Level 3 - 03 실습 완료!")


if __name__ == "__main__":
    pd.set_option("display.width", 160)
    main()
