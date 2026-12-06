#!/usr/bin/env python3
"""
Week 26 - Level 3 - 실습 02: 품질 알림 정책(Alert Policy) + 서킷 브레이커

격리만 하고 아무도 모르면 격리 테이블은 '데이터 무덤'이 됩니다. 반대로 모든 실패마다 알림을 보내면
알림 피로(alert fatigue)로 아무도 알림을 보지 않게 됩니다. 그래서 '정책'이 필요합니다.

  격리율 = 0                     → OK       : 알림 없음, 진행
  0 < 격리율 < HALT_RATE         → WARN     : 담당 채널 알림, 진행 (정상 행은 마트까지 흘려보냄)
  격리율 ≥ HALT_RATE 또는 배치 거부 → CRITICAL : 즉시 알림, 파이프라인 중단(서킷 브레이커 OPEN)

알림 전송(dispatch)
  - 항상 로컬 아웃박스(alerts_outbox.jsonl)에 기록합니다 → 별도 계정 없이 실습 가능
  - 환경변수 DQ_SLACK_WEBHOOK_URL 이 설정된 경우에만 Slack Incoming Webhook으로 실제 전송합니다
  - 같은 (batch_id, severity) 알림은 한 번만 보냅니다 (재실행 시 중복 알림 방지 = dedupe)
"""
import importlib
import json
import os
import sys
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

LEVEL_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(LEVEL_DIR))
sys.path.insert(0, str(LEVEL_DIR.parent))
router = importlib.import_module("01_quarantine_router")
from dq_common.orders_contract import read_batch  # noqa: E402
from dq_common.paths import CLEAN_BATCH, DIRTY_BATCH, DRIFT_BATCH  # noqa: E402

HALT_RATE = float(os.environ.get("DQ_HALT_RATE", "0.25"))
DEFAULT_OUTBOX = LEVEL_DIR / "alerts_outbox.jsonl"


@dataclass
class PolicyDecision:
    severity: str        # OK | WARN | CRITICAL
    action: str          # CONTINUE | HALT
    reason: str


def evaluate_policy(result, halt_rate: float = HALT_RATE) -> PolicyDecision:
    if result.batch_rejected:
        return PolicyDecision("CRITICAL", "HALT", f"스키마 계약 위반으로 배치 거부 ({result.reject_reason})")
    rate = result.quarantine_rate
    if rate == 0:
        return PolicyDecision("OK", "CONTINUE", "계약 위반 없음")
    if rate >= halt_rate:
        return PolicyDecision("CRITICAL", "HALT", f"격리율 {rate:.0%} ≥ 임계치 {halt_rate:.0%}")
    return PolicyDecision("WARN", "CONTINUE", f"격리율 {rate:.0%} < 임계치 {halt_rate:.0%}, 정상 행만 진행")


def build_alert(result, decision: PolicyDecision, pipeline: str = "orders_daily") -> dict:
    """Slack Incoming Webhook 형식(text + blocks)의 알림 페이로드를 만듭니다."""
    emoji = {"WARN": "🟡", "CRITICAL": "🔴"}.get(decision.severity, "🟢")
    top_rules = ""
    if len(result.by_rule):
        top_rules = "\n".join(f"• `{r.rule}` × {r.failed_rows}" for r in result.by_rule.head(5).itertuples())
    text = f"{emoji} [{decision.severity}] {pipeline} {result.batch_id}: {decision.reason} → {decision.action}"
    return {
        "dedupe_key": f"{pipeline}:{result.batch_id}:{decision.severity}",
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "severity": decision.severity,
        "action": decision.action,
        "text": text,
        "blocks": [
            {"type": "section", "text": {"type": "mrkdwn", "text": f"*{text}*"}},
            {"type": "section", "fields": [
                {"type": "mrkdwn", "text": f"*전체 행*\n{result.total_rows}"},
                {"type": "mrkdwn", "text": f"*격리 행*\n{len(result.quarantine)}"},
            ]},
            *([{"type": "section", "text": {"type": "mrkdwn", "text": f"*주요 위반 규칙*\n{top_rules}"}}] if top_rules else []),
            {"type": "context", "elements": [{"type": "mrkdwn", "text":
                f"검토: `SELECT * FROM orders_quarantine WHERE batch_id = '{result.batch_id}' AND review_status = 'open'`"}]},
        ],
    }


def already_sent(outbox: Path, dedupe_key: str) -> bool:
    if not outbox.exists():
        return False
    with outbox.open(encoding="utf-8") as f:
        return any(json.loads(line)["dedupe_key"] == dedupe_key for line in f if line.strip())


def dispatch(alert: dict, outbox: Path = DEFAULT_OUTBOX) -> str:
    """알림을 아웃박스에 기록하고, 웹훅이 설정돼 있으면 실제로 전송합니다."""
    if alert["severity"] == "OK":
        return "skipped (OK)"
    if already_sent(outbox, alert["dedupe_key"]):
        return "deduped (이미 보낸 알림)"
    webhook = os.environ.get("DQ_SLACK_WEBHOOK_URL")
    channel = "outbox"
    if webhook:
        body = json.dumps({"text": alert["text"], "blocks": alert["blocks"]}).encode("utf-8")
        req = urllib.request.Request(webhook, data=body, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            channel = f"slack (HTTP {resp.status})"
    with outbox.open("a", encoding="utf-8") as f:
        f.write(json.dumps({**alert, "delivered_via": channel}, ensure_ascii=False) + "\n")
    return f"sent → {channel}"


def main(db_path: Path = router.DEFAULT_DB, outbox: Path = DEFAULT_OUTBOX):
    print("=" * 70)
    print(f"🚨 [Level 3-02] 알림 정책 + 서킷 브레이커 (HALT_RATE={HALT_RATE:.0%})")
    print("=" * 70)
    import duckdb
    con = duckdb.connect(str(db_path))
    try:
        for run in (1, 2):
            print(f"\n── 실행 {run}회차 {'(재실행: 중복 알림이 억제되어야 함)' if run == 2 else ''}")
            for path in [CLEAN_BATCH, DIRTY_BATCH, DRIFT_BATCH]:
                result = router.route_batch(read_batch(path), router.batch_id_from(path))
                router.persist(con, result)
                decision = evaluate_policy(result)
                status = dispatch(build_alert(result, decision), outbox)
                breaker = "🔌 OPEN (중단)" if decision.action == "HALT" else "CLOSED"
                print(f"   {result.batch_id}: {decision.severity:<8} 서킷={breaker:<12} 알림={status}")
    finally:
        con.close()

    print(f"\n📬 아웃박스 {outbox.name} 의 최근 알림 텍스트")
    for line in outbox.read_text(encoding="utf-8").splitlines()[-2:]:
        print("   " + json.loads(line)["text"])
    if not os.environ.get("DQ_SLACK_WEBHOOK_URL"):
        print("\n   ℹ️ DQ_SLACK_WEBHOOK_URL 이 없으므로 실제 Slack 전송은 하지 않았습니다 (아웃박스 기록만).")
    print("\n🎉 Level 3 - 02 실습 완료!")


if __name__ == "__main__":
    main()
