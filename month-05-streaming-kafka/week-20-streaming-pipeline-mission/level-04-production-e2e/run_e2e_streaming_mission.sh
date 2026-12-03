#!/usr/bin/env bash
# ==============================================================================
# Month 5 종합 미션: Real-Time Streaming Data Pipeline E2E 자동 실행 및 검증
#   1) Kafka 브로커 기동 (docker compose)   2) 브로커 healthy 대기
#   3) JAVA_HOME(Java 17) 설정             4) 실제 이벤트 생성 → Spark 이상거래 파이프라인
#   5) 레이크하우스(mart/alerts/metrics) 쿼리 검증  6) 이상거래 탐지 & 정상 적재 assert
# ==============================================================================
set -euo pipefail

cd "$(dirname "$0")"

DB_PATH="/tmp/w20_lakehouse.db"
# 학습자가 브로커를 계속 띄워두고 싶으면 TEARDOWN=0 으로 실행하세요 (기본: 종료 후 유지).
TEARDOWN="${TEARDOWN:-0}"
# Java 17 경로 (환경에 맞게 조정)
export JAVA_HOME="${JAVA_HOME:-/Users/jason/Library/Java/JavaVirtualMachines/jbr-17.0.7/Contents/Home}"

echo "========================================================================"
echo "🌟 [Month 5 종합 미션] Real-Time Streaming Data Pipeline E2E 검증 시작"
echo "========================================================================"

# ── Step 1: Kafka 브로커 기동 ────────────────────────────────────────────────
echo "⚙️ [Step 1] Kafka KRaft 브로커 기동 (docker compose up -d)..."
docker compose up -d

# ── Step 2: 브로커 healthy 대기 (결정론적) ──────────────────────────────────
echo "⏳ [Step 2] 브로커 도달성 대기..."
READY=0
for i in $(seq 1 30); do
  if python3 -c "from confluent_kafka.admin import AdminClient; import sys; \
b=AdminClient({'bootstrap.servers':'localhost:9092'}).list_topics(timeout=5).brokers; \
sys.exit(0 if b else 1)" 2>/dev/null; then
    echo "  🟢 브로커 준비 완료 (시도 ${i}회)"
    READY=1
    break
  fi
  sleep 2
done
if [ "$READY" -ne 1 ]; then
  echo "  ❌ 브로커가 준비되지 않았습니다."
  exit 1
fi

# ── Step 3: 이전 산출물 정리 ────────────────────────────────────────────────
rm -f "$DB_PATH"
echo "☕ [Step 3] JAVA_HOME=$JAVA_HOME"

# ── Step 4: 실제 파이프라인 구동 (생성 → Spark 이상거래 → 레이크하우스 적재) ──
echo "🚀 [Step 4] 실시간 파이프라인 실행 (Kafka Producer → Spark Streaming → SQLite Lakehouse)..."
python3 -c "
import sys
sys.path.insert(0, 'scripts')
from streaming_pipeline_engine import RealTimeStreamingPipelineEngine, build_sample_events

engine = RealTimeStreamingPipelineEngine('$DB_PATH')
metrics = engine.run(build_sample_events())
print('  결과 지표:', metrics)
assert metrics['processed_count'] == 6, '처리 건수 불일치'
assert metrics['fraud_count'] == 3, '이상거래 탐지 건수 불일치'
assert metrics['clean_count'] == 3, '정상 적재 건수 불일치'
"

# ── Step 5: 레이크하우스 durable 적재 결과 쿼리 검증 ────────────────────────
echo ""
echo "🔍 [Step 5] 레이크하우스 싱크 테이블 쿼리 검증:"
python3 -c "
import sqlite3
conn = sqlite3.connect('$DB_PATH')
cur = conn.cursor()
print('📊 [realtime_orders_mart] (정상 주문):')
for r in cur.execute('SELECT order_id, user_id, amount, country FROM realtime_orders_mart ORDER BY order_id'):
    print('  •', r)
print('🚨 [fraud_alerts] (이상 거래):')
for r in cur.execute('SELECT order_id, amount, country, fraud_reason FROM fraud_alerts ORDER BY order_id'):
    print('  •', r)
print('⏱️ [streaming_metrics]:')
for r in cur.execute('SELECT batch_id, processed_count, fraud_count, clean_count, latency_ms FROM streaming_metrics'):
    print('  •', r)

# ── Step 6: 최종 assert (이상거래 격리 + 정상 적재) ──
mart = {row[0] for row in cur.execute('SELECT order_id FROM realtime_orders_mart')}
alerts = {row[0] for row in cur.execute('SELECT order_id FROM fraud_alerts')}
conn.close()

assert alerts == {'LIVE-102','LIVE-104','LIVE-105'}, f'이상거래 탐지 오류: {alerts}'
assert mart == {'LIVE-101','LIVE-103','LIVE-106'}, f'정상 적재 오류: {mart}'
assert not (mart & alerts), '정상/이상 교차 오염 발생'
print()
print('✅ [PASS] 이상거래 3건 격리 + 정상 주문 3건 durable 적재 검증 완료!')
"

# ── Step 7: (선택) 브로커 정리 ───────────────────────────────────────────────
if [ "$TEARDOWN" -eq 1 ]; then
  echo ""
  echo "🧹 [Step 7] 브로커 종료 (docker compose down)..."
  docker compose down
else
  echo ""
  echo "💡 브로커는 계속 실행 중입니다 (다음 실습 재사용). 종료하려면: TEARDOWN=1 bash $(basename "$0")"
fi

echo ""
echo "🏆 축하합니다! Month 5 종합 미션 (Kafka + Spark Structured Streaming)을 완벽히 통과했습니다!"
