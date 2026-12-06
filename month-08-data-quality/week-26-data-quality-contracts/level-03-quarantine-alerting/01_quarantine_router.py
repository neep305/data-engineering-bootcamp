#!/usr/bin/env python3
"""
Week 26 - Level 3 - 실습 01: 격리(Quarantine) 라우터

'불량 행이 하나라도 있으면 전체 배치 실패'는 안전하지만, 정상 데이터까지 늦춥니다.
'불량 행을 그냥 버리기'는 빠르지만, 데이터가 조용히 사라집니다(silent data loss).

격리 패턴은 그 중간입니다.
  ┌──────────┐   계약 검증   ┌──────────────┐
  │ raw 배치 │ ───────────▶ │ orders_clean │  정상 행 → 다음 단계(dbt)로
  └──────────┘      │        └──────────────┘
                    └──────▶ ┌──────────────────┐
                             │ orders_quarantine│  불량 행 + 사유(dq_reasons) 보관 → 사람이 검토/재처리
                             └──────────────────┘
두 가지 실패를 구분하는 것이 핵심입니다.
  - 행 단위 실패(row-level)   : 특정 행만 문제 → 그 행만 격리, 나머지는 진행
  - 배치 단위 실패(batch-level): 컬럼 누락/이름 변경 등 '모양' 문제 → 배치 전체를 거부(reject)
"""
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

import duckdb
import pandas as pd
import pandera.errors as pa_errors

WEEK_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WEEK_DIR))
from dq_common.failure_report import has_schema_level_failure, summarize_failures  # noqa: E402
from dq_common.orders_contract import ORDER_COLUMNS, OrdersContract, read_batch  # noqa: E402
from dq_common.paths import CLEAN_BATCH, DIRTY_BATCH, DRIFT_BATCH  # noqa: E402

DEFAULT_DB = Path(__file__).resolve().parent / "week26_l3.duckdb"


@dataclass
class RoutingResult:
    batch_id: str
    total_rows: int
    valid: pd.DataFrame                      # 계약 타입으로 변환된 정상 행
    quarantine: pd.DataFrame                 # 원본(문자열) 그대로 + source_row + dq_reasons
    batch_rejected: bool = False
    reject_reason: str = ""
    by_rule: pd.DataFrame = field(default_factory=pd.DataFrame)

    @property
    def quarantine_rate(self) -> float:
        return len(self.quarantine) / self.total_rows if self.total_rows else 0.0


def route_batch(raw: pd.DataFrame, batch_id: str) -> RoutingResult:
    """계약으로 배치를 검증해 정상/격리로 나눕니다."""
    try:
        valid = OrdersContract.validate(raw, lazy=True)
        return RoutingResult(batch_id, len(raw), valid, raw.iloc[0:0].assign(source_row=[], dq_reasons=[]))
    except pa_errors.SchemaErrors as err:
        fc = err.failure_cases

    if has_schema_level_failure(fc):
        # 배치 단위 실패: 행을 골라낼 수 없으므로 전체를 격리하고 거부합니다.
        schema_issues = fc[fc["index"].isna()]
        reason = "; ".join(sorted(f"{r.check}:{r.failure_case}" for r in schema_issues.itertuples()))
        quarantine = raw.reset_index(names="source_row").assign(dq_reasons=f"batch_rejected: {reason}")
        return RoutingResult(batch_id, len(raw), raw.iloc[0:0], quarantine, True, reason)

    by_rule, by_row = summarize_failures(fc)
    bad_idx = by_row["index"].astype(int).tolist()
    quarantine = raw.loc[bad_idx].reset_index(names="source_row")
    quarantine["dq_reasons"] = by_row["dq_reasons"].values
    # 남은 행을 다시 계약에 통과시켜 '타입 변환된' 정상 데이터만 다음 단계로 넘깁니다.
    valid = OrdersContract.validate(raw.drop(index=bad_idx), lazy=True)
    return RoutingResult(batch_id, len(raw), valid, quarantine, by_rule=by_rule)


def ensure_tables(con: duckdb.DuckDBPyConnection) -> None:
    con.execute("""
        CREATE TABLE IF NOT EXISTS orders_clean (
            order_id VARCHAR, customer_id VARCHAR, order_ts TIMESTAMP, amount DOUBLE,
            currency VARCHAR, status VARCHAR, country VARCHAR,
            batch_id VARCHAR, loaded_at TIMESTAMP
        )""")
    raw_cols = ", ".join(f"{c} VARCHAR" for c in ORDER_COLUMNS)
    con.execute(f"""
        CREATE TABLE IF NOT EXISTS orders_quarantine (
            batch_id VARCHAR, source_row INTEGER, {raw_cols},
            dq_reasons VARCHAR,
            review_status VARCHAR,     -- open | replayed | discarded  (주문 status 컬럼과 구분)
            quarantined_at TIMESTAMP, resolved_at TIMESTAMP
        )""")


def persist(con: duckdb.DuckDBPyConnection, result: RoutingResult) -> None:
    """같은 batch_id로 다시 실행해도 결과가 같도록(멱등) 해당 배치를 지우고 다시 씁니다."""
    ensure_tables(con)
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    con.execute("BEGIN")
    con.execute("DELETE FROM orders_clean WHERE batch_id = ?", [result.batch_id])
    con.execute("DELETE FROM orders_quarantine WHERE batch_id = ?", [result.batch_id])
    if len(result.valid):
        clean = result.valid[ORDER_COLUMNS].assign(batch_id=result.batch_id, loaded_at=now)
        con.register("clean_df", clean)
        con.execute("INSERT INTO orders_clean SELECT * FROM clean_df")
        con.unregister("clean_df")
    if len(result.quarantine):
        q = result.quarantine.reindex(columns=["source_row"] + ORDER_COLUMNS + ["dq_reasons"]).astype(object)
        q = q.where(q.notna(), None)
        q.insert(0, "batch_id", result.batch_id)
        q["review_status"], q["quarantined_at"], q["resolved_at"] = "open", now, None
        con.register("q_df", q)
        con.execute("INSERT INTO orders_quarantine SELECT * FROM q_df")
        con.unregister("q_df")
    con.execute("COMMIT")


def batch_id_from(path: Path) -> str:
    return path.stem.split("_")[1]          # orders_2026-11-02_dirty.csv → 2026-11-02


def main(db_path: Path = DEFAULT_DB):
    print("=" * 70)
    print("🚧 [Level 3-01] 격리(Quarantine) 라우터")
    print("=" * 70)
    con = duckdb.connect(str(db_path))
    try:
        for path in [CLEAN_BATCH, DIRTY_BATCH, DRIFT_BATCH]:
            result = route_batch(read_batch(path), batch_id_from(path))
            persist(con, result)
            verdict = "⛔ 배치 거부" if result.batch_rejected else "➡️  진행"
            print(f"\n▶ {path.name}")
            print(f"   정상 {len(result.valid):>2}행 / 격리 {len(result.quarantine):>2}행 "
                  f"(격리율 {result.quarantine_rate:.0%}) → {verdict}")
            if result.batch_rejected:
                print(f"   사유: {result.reject_reason}")

        print("\n📦 orders_quarantine (행 단위 격리만 표시)")
        df = con.execute("""
            SELECT batch_id, source_row, order_id, currency, status, amount, dq_reasons
            FROM orders_quarantine WHERE dq_reasons NOT LIKE 'batch_rejected%'
            ORDER BY batch_id, source_row""").df()
        print("   " + df.to_string(index=False).replace("\n", "\n   "))
        totals = con.execute("SELECT (SELECT count(*) FROM orders_clean), (SELECT count(*) FROM orders_quarantine)").fetchone()
        source_rows = sum(len(read_batch(p)) for p in [CLEAN_BATCH, DIRTY_BATCH, DRIFT_BATCH])
        lost = source_rows - totals[0] - totals[1]
        print(f"\n   합계: orders_clean {totals[0]}행 + orders_quarantine {totals[1]}행 = 원본 {source_rows}행 → 유실 {lost}행")
    finally:
        con.close()
    print("\n🎉 Level 3 - 01 실습 완료!")


if __name__ == "__main__":
    main()
