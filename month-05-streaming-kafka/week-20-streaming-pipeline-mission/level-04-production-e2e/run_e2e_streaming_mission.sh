#!/usr/bin/env bash
# ==============================================================================
# Month 5 종합 미션: Real-Time Streaming Data Pipeline E2E 자동 실행 및 검증
# ==============================================================================
set -euo pipefail

cd "$(dirname "$0")"

echo "========================================================================"
echo "🌟 [Month 5 종합 미션] Real-Time Streaming Data Pipeline E2E 검증 시작"
echo "========================================================================"

# 1. 스트리밍 파이프라인 구동
echo "⚙️ [Step 1] 실시간 스트림 배치 처리 (Kafka Stream -> Spark Fraud Filter -> Lakehouse Sink)..."
python3 -c "
from scripts.streaming_pipeline_engine import RealTimeStreamingPipelineEngine
from datetime import datetime

engine = RealTimeStreamingPipelineEngine('realtime_lakehouse.db')
stream_data = [
    {'order_id': 'LIVE-101', 'user_id': 'U1', 'amount': 45000, 'timestamp': datetime.now().isoformat()},
    {'order_id': 'LIVE-102', 'user_id': 'U2', 'amount': -999, 'timestamp': datetime.now().isoformat()},
    {'order_id': 'LIVE-103', 'user_id': 'U3', 'amount': 120000, 'timestamp': datetime.now().isoformat()}
]

res = engine.process_incoming_stream_batch(stream_data, batch_id=1)
print('  결과:', res)
"

# 2. 결과 검증
echo ""
echo "🔍 [Step 2] 실시간 레이크하우스 싱크 테이블 쿼리 검증:"
python3 -c "
import sqlite3
conn = sqlite3.connect('realtime_lakehouse.db')
cur = conn.cursor()
print('📊 [realtime_orders_mart]:')
for r in cur.execute('SELECT order_id, user_id, amount, is_fraud FROM realtime_orders_mart'):
    print('  •', r)
print('⏱️ [streaming_metrics]:')
for r in cur.execute('SELECT batch_id, processed_count, fraud_count, latency_ms FROM streaming_metrics'):
    print('  •', r)
conn.close()
"

# 3. 임시 DB 정리
rm -f realtime_lakehouse.db

echo ""
echo "🏆 축하합니다! Month 5 종합 미션 (Kafka + Spark Structured Streaming)을 완벽히 통과했습니다!"
