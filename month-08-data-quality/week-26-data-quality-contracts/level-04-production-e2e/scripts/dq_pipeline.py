#!/usr/bin/env python3
"""
Week 26 - Level 4: 데이터 품질 게이트가 내장된 프로덕션 배치 파이프라인 (E2E)

배치 하나가 거치는 단계
  [1 수집] CSV 읽기 (모든 값 문자열)
  [2 게이트] pandera 계약 검증 → 정상/격리 분리                      (Level 1, 3-01)
  [3 정책]  격리율·배치 거부 여부로 OK / WARN / CRITICAL 판정         (Level 3-02)
  [4 알림]  아웃박스 기록 (+ DQ_SLACK_WEBHOOK_URL 이 있으면 Slack 전송)  (Level 3-02)
  [5 변환]  서킷이 닫혀 있을 때만 dbt build (계약 + data test)          (Level 2)
  [6 기록]  dq_run_log 테이블에 실행 결과를 남김 → 품질 추세 대시보드의 원천

사용법
  python scripts/dq_pipeline.py                      # data/ 의 3개 배치를 날짜 순으로 처리
  python scripts/dq_pipeline.py --batch data/orders_2026-11-02_dirty.csv
  python scripts/dq_pipeline.py --verify             # 처리 후 E2E 기대 결과를 검증
"""
import argparse
import importlib.util
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import duckdb

LEVEL_DIR = Path(__file__).resolve().parents[1]
WEEK_DIR = LEVEL_DIR.parent
DBT_DIR = LEVEL_DIR / "dbt"
DB_PATH = Path(os.environ.get("DQ_E2E_DUCKDB", LEVEL_DIR / "dq_e2e.duckdb")).resolve()
OUTBOX = LEVEL_DIR / "alerts_outbox.jsonl"

sys.path.insert(0, str(WEEK_DIR))
sys.path.insert(0, str(WEEK_DIR / "level-03-quarantine-alerting"))
from dq_common.dbt_runner import run_dbt  # noqa: E402
from dq_common.orders_contract import read_batch  # noqa: E402
from dq_common.paths import CLEAN_BATCH, DIRTY_BATCH, DRIFT_BATCH  # noqa: E402


def load_lesson(name: str):
    """Level 3의 실습 파일(숫자로 시작하는 모듈)을 그대로 재사용합니다."""
    path = WEEK_DIR / "level-03-quarantine-alerting" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


router = load_lesson("01_quarantine_router")
policy = load_lesson("02_alert_policy")


def log_run(batch_id, result, decision, dbt_status):
    with duckdb.connect(str(DB_PATH)) as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS dq_run_log (
                run_at TIMESTAMP, batch_id VARCHAR, total_rows INTEGER, quarantined_rows INTEGER,
                quarantine_rate DOUBLE, severity VARCHAR, action VARCHAR, dbt_status VARCHAR, reason VARCHAR
            )""")
        con.execute(
            "INSERT INTO dq_run_log VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [datetime.now(timezone.utc).replace(tzinfo=None), batch_id, result.total_rows, len(result.quarantine),
             result.quarantine_rate, decision.severity, decision.action, dbt_status, decision.reason],
        )


def process_batch(path: Path) -> str:
    batch_id = router.batch_id_from(path)
    print(f"\n{'─' * 70}\n📦 배치 {batch_id}  ({path.name})")

    result = router.route_batch(read_batch(path), batch_id)                       # [1][2]
    with duckdb.connect(str(DB_PATH)) as con:
        router.persist(con, result)
    print(f"  [2 게이트] 정상 {len(result.valid)}행 / 격리 {len(result.quarantine)}행")

    decision = policy.evaluate_policy(result)                                       # [3]
    print(f"  [3 정책]  {decision.severity} → {decision.action} ({decision.reason[:70]})")
    print(f"  [4 알림]  {policy.dispatch(policy.build_alert(result, decision), OUTBOX)}")  # [4]

    if decision.action == "HALT":                                                   # [5]
        dbt_status = "skipped (circuit open)"
        print("  [5 변환]  ⛔ 서킷 OPEN — dbt build 를 실행하지 않습니다. 마트는 이전 상태 유지")
    else:
        env = {"DQ_E2E_DUCKDB": str(DB_PATH)}
        r = run_dbt(DBT_DIR, ["build"], env=env, quiet=True)
        done = [line for line in r.stdout.splitlines() if "Done." in line]
        dbt_status = "success"
        print(f"  [5 변환]  ✅ dbt build — {done[-1].split('Done.')[-1].strip() if done else 'ok'}")

    log_run(batch_id, result, decision, dbt_status)                                 # [6]
    return decision.action


def verify() -> None:
    """E2E 기대 결과 검증. 하나라도 어긋나면 종료 코드 1."""
    print(f"\n{'=' * 70}\n🔍 E2E 검증\n{'=' * 70}")
    with duckdb.connect(str(DB_PATH), read_only=True) as con:
        log = {r[0]: r[1:] for r in con.execute(
            "SELECT batch_id, severity, action, dbt_status, quarantined_rows FROM dq_run_log "
            "QUALIFY row_number() OVER (PARTITION BY batch_id ORDER BY run_at DESC) = 1").fetchall()}
        mart_dates = {str(r[0]) for r in con.execute("SELECT DISTINCT order_date FROM fct_daily_revenue").fetchall()}
        clean_dupes = con.execute(
            "SELECT count(*) FROM (SELECT order_id FROM orders_clean GROUP BY 1 HAVING count(*) > 1)").fetchone()[0]
        reconcile = con.execute("""
            SELECT b.batch_id, b.total_rows,
                   (SELECT count(*) FROM orders_clean c WHERE c.batch_id = b.batch_id)
                 + (SELECT count(*) FROM orders_quarantine q WHERE q.batch_id = b.batch_id) AS accounted
            FROM (SELECT batch_id, any_value(total_rows) AS total_rows FROM dq_run_log GROUP BY 1) b""").fetchall()

    checks = [
        ("정상 배치(11-01)는 OK + dbt 성공", log.get("2026-11-01", ())[:3] == ("OK", "CONTINUE", "success")),
        ("불량 배치(11-02)는 WARN + 8행 격리 + dbt 성공",
         log.get("2026-11-02", ()) == ("WARN", "CONTINUE", "success", 8)),
        ("스키마 드리프트 배치(11-03)는 CRITICAL + dbt 미실행",
         log.get("2026-11-03", ())[:3] == ("CRITICAL", "HALT", "skipped (circuit open)")),
        ("마트에는 11-01, 11-02만 존재 (거부된 11-03 미반영)", mart_dates == {"2026-11-01", "2026-11-02"}),
        ("orders_clean 에 중복 order_id 없음", clean_dupes == 0),
        ("행 유실 없음: 원본 행 수 = 정상 + 격리", all(total == acc for _, total, acc in reconcile)),
        ("알림 아웃박스에 WARN·CRITICAL 각 1건 (중복 없음)",
         OUTBOX.exists() and len(OUTBOX.read_text(encoding="utf-8").splitlines()) == 2),
    ]
    for name, ok in checks:
        print(f"  {'✅' if ok else '❌'} {name}")
    if not all(ok for _, ok in checks):
        raise SystemExit("❌ E2E 검증 실패")
    print("\n🎉 E2E 검증 통과!")


def main():
    parser = argparse.ArgumentParser(description="Week 26 데이터 품질 게이트 파이프라인")
    parser.add_argument("--batch", type=Path, action="append", help="처리할 CSV (여러 번 지정 가능)")
    parser.add_argument("--verify", action="store_true", help="처리 후 E2E 기대 결과 검증")
    args = parser.parse_args()

    print("=" * 70)
    print(f"🏭 [Week 26 - Level 4] 품질 게이트 배치 파이프라인  (DuckDB: {DB_PATH.name})")
    print("=" * 70)
    batches = args.batch or [CLEAN_BATCH, DIRTY_BATCH, DRIFT_BATCH]
    for path in batches:
        process_batch(path.resolve())
    if args.verify:
        verify()


if __name__ == "__main__":
    main()
