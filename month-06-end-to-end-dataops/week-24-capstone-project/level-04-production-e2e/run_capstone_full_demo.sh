#!/usr/bin/env bash
# ==============================================================================
# Week 24 최종 캡스톤: End-to-End Enterprise Data Platform 원클릭 자동 시연
#
#   실제 인프라(Kafka + PostgreSQL)를 Docker 로 기동하고, 실제 Spark(local[*])
#   배치 잡으로 Kafka ➔ Bronze ➔ Silver ➔ Gold ➔ PostgreSQL 파이프라인을
#   엔드투엔드로 구동합니다. (SQLite 시뮬레이션이 아님)
#
#   사용법:
#     bash run_capstone_full_demo.sh              # 실행 후 인프라 유지(직접 조회 가능)
#     bash run_capstone_full_demo.sh --teardown   # 실행 후 docker compose down 까지 수행
# ==============================================================================
set -euo pipefail

cd "$(dirname "$0")"

TEARDOWN=false
if [[ "${1:-}" == "--teardown" ]]; then
  TEARDOWN=true
fi

# docker compose v2(플러그인) / v1 자동 감지
if docker compose version >/dev/null 2>&1; then
  DC="docker compose"
elif command -v docker-compose >/dev/null 2>&1; then
  DC="docker-compose"
else
  echo "❌ docker compose 를 찾을 수 없습니다. Docker Desktop 설치/기동을 확인하세요."
  exit 1
fi

echo "========================================================================"
echo "🏆 [Week 24 최종 캡스톤] End-to-End Enterprise Data Platform 가동"
echo "========================================================================"

# ------------------------------------------------------------------------------
# Step 0. Java 확인 (PySpark 3.5.1 은 Java 17 필요)
# ------------------------------------------------------------------------------
if command -v /usr/libexec/java_home >/dev/null 2>&1; then
  export JAVA_HOME="$(/usr/libexec/java_home -v 17 2>/dev/null || echo "${JAVA_HOME:-}")"
fi
echo "☕ JAVA_HOME=${JAVA_HOME:-(system default)}"

# ------------------------------------------------------------------------------
# Step 1. 인프라 기동
# ------------------------------------------------------------------------------
echo ""
echo "⚙️ [Step 1] Docker 인프라(Kafka + Spark + PostgreSQL) 기동..."
$DC up -d

# ------------------------------------------------------------------------------
# Step 2. 서비스 헬스체크 폴링 (sleep 이 아닌 실제 readiness 확인)
# ------------------------------------------------------------------------------
echo ""
echo "🩺 [Step 2] 서비스 준비 상태 폴링 (Kafka / PostgreSQL)..."

wait_for_healthy() {
  local svc="$1"
  local max_wait="${2:-120}"
  local waited=0
  while true; do
    local cid
    cid="$($DC ps -q "$svc" 2>/dev/null || true)"
    if [[ -n "$cid" ]]; then
      local status
      status="$(docker inspect -f '{{.State.Health.Status}}' "$cid" 2>/dev/null || echo "unknown")"
      if [[ "$status" == "healthy" ]]; then
        echo "   ✅ $svc: healthy"
        return 0
      fi
    fi
    if (( waited >= max_wait )); then
      echo "   ❌ $svc 가 ${max_wait}s 내에 healthy 상태가 되지 않았습니다."
      $DC logs --tail 30 "$svc" || true
      return 1
    fi
    sleep 3
    waited=$((waited + 3))
    echo "   ⏳ $svc 대기 중... (${waited}s / ${max_wait}s, 현재: ${status:-starting})"
  done
}

wait_for_healthy kafka 150
wait_for_healthy postgres-dw 120

# ------------------------------------------------------------------------------
# Step 3. 마스터 파이프라인 구동 (Kafka ➔ Spark ➔ PostgreSQL)
# ------------------------------------------------------------------------------
echo ""
echo "🚀 [Step 3] 캡스톤 마스터 파이프라인 구동 (실제 Kafka ➔ Spark ➔ PostgreSQL)..."
python3 scripts/capstone_master_pipeline.py

# ------------------------------------------------------------------------------
# Step 4. PostgreSQL Gold 마트 서빙 검증 (컨테이너 내부 psql 로 실제 조회)
# ------------------------------------------------------------------------------
echo ""
echo "🔍 [Step 4] PostgreSQL DW 의 Gold RFM 마트 조회 및 서빙 검증:"
$DC exec -T postgres-dw psql -U de_user -d capstone_dw -c \
  "SELECT user_id, recency_days, frequency, monetary, customer_tier FROM gold_rfm_customer_mart ORDER BY monetary DESC;"

ROW_COUNT="$($DC exec -T postgres-dw psql -U de_user -d capstone_dw -tAc \
  "SELECT COUNT(*) FROM gold_rfm_customer_mart;" | tr -d '[:space:]')"
echo "   📊 gold_rfm_customer_mart 총 행 수: ${ROW_COUNT}"

# ------------------------------------------------------------------------------
# Step 5. 정리 (opt-in). 기본은 인프라 유지 → 학습자가 Postgres/Kafka 직접 확인 가능
# ------------------------------------------------------------------------------
echo ""
if $TEARDOWN; then
  echo "🧹 [Step 5] --teardown 플래그 감지: docker compose down 수행..."
  $DC down
  echo "   ✅ 인프라 정리 완료."
else
  echo "ℹ️ [Step 5] 인프라를 유지합니다. 직접 확인해 보세요:"
  echo "     - PostgreSQL: docker compose exec postgres-dw psql -U de_user -d capstone_dw"
  echo "     - Kafka 토픽: docker compose exec kafka kafka-console-consumer \\"
  echo "                     --bootstrap-server localhost:9092 --topic capstone.raw.events --from-beginning"
  echo "     - 종료 시   : docker compose down   (또는 이 스크립트를 --teardown 으로 재실행)"
fi

echo ""
echo "========================================================================"
echo "🎓 축하합니다! 6개월 데이터 엔지니어링 전체 부트캠프를 수료하셨습니다!"
echo "   실제 Kafka ➔ Spark ➔ PostgreSQL E2E 파이프라인이 검증되었습니다."
echo "========================================================================"
