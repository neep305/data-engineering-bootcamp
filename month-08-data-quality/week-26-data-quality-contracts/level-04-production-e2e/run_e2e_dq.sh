#!/usr/bin/env bash
# Week 26 - Level 4: 데이터 품질 게이트 E2E 원클릭 검증
#
# 실행 위치와 무관하게 동작합니다:
#   bash month-08-data-quality/week-26-data-quality-contracts/level-04-production-e2e/run_e2e_dq.sh
#
# ⚠️ 이 스크립트는 '이 폴더 안의' 학습용 산출물만 지웁니다:
#    dq_e2e.duckdb(.wal), alerts_outbox.jsonl, dbt/target, dbt/logs
#    DQ_E2E_DUCKDB 환경변수로 다른 경로를 지정했다면 그 파일은 지우지 않습니다.
set -euo pipefail

LEVEL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$LEVEL_DIR"

for cmd in python dbt; do
  command -v "$cmd" >/dev/null 2>&1 || { echo "❌ '$cmd' 명령이 없습니다. Week 26 README의 환경 설정을 먼저 진행하세요."; exit 1; }
done

echo "🧹 이전 실행 산출물 정리 (이 폴더 내부만)"
rm -f "$LEVEL_DIR/dq_e2e.duckdb" "$LEVEL_DIR/dq_e2e.duckdb.wal" "$LEVEL_DIR/alerts_outbox.jsonl"
rm -rf "$LEVEL_DIR/dbt/target" "$LEVEL_DIR/dbt/logs"

echo "🚀 1차 실행: 3개 배치 처리 + 검증"
python scripts/dq_pipeline.py --verify

echo
echo "🔁 2차 실행(재실행): 멱등성과 알림 중복 억제 확인"
python scripts/dq_pipeline.py --verify

echo
echo "✅ Week 26 Level 4 E2E 완료"
