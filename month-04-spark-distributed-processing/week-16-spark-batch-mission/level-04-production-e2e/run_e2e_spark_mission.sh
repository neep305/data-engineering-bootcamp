#!/usr/bin/env bash
# ==============================================================================
# Month 4 종합 미션: Spark Big Data Batch Pipeline E2E 자동 실행 및 검증
# ==============================================================================
set -euo pipefail

cd "$(dirname "$0")"

echo "========================================================================"
echo "🌟 [Month 4 종합 미션] Spark Big Data Batch Pipeline E2E 검증 시작"
echo "========================================================================"

# 1. Spark 분산 배치 엔진 구동 (기본: local[*], Docker/클러스터 불필요)
#    * 선택: docker-compose로 spark://localhost:7077 스탠드얼론 클러스터에 연결 가능(README 참고)
echo "⚙️ [Step 1] Spark 분산 배치 엔진 구동 (Ingestion -> Broadcast Join -> RFM Mart -> DQ)..."
python3 -c "
from scripts.spark_batch_engine import SparkBatchMasterEngine
engine = SparkBatchMasterEngine()
res = engine.run_e2e_pipeline()
print('  결과:', res)
print('\n📊 [RFM User Segment Mart]:')
for uid, d in engine.mart_results.items():
    tier = d['tier']
    orders = d['total_orders']
    spend = d['total_spend_usd']
    print(f'  • {uid}: Tier={tier}, Orders={orders}, TotalSpend=\${spend:.2f}')
"

echo ""
echo "🏆 축하합니다! Month 4 종합 미션 (Spark Architecture + Performance Tuning)을 완벽히 통과했습니다!"
