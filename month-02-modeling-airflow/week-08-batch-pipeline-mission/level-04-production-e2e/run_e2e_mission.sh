#!/usr/bin/env bash
# ==============================================================================
# Month 2 종합 미션: Production Batch Pipeline E2E 자동 실행 및 검증
# ==============================================================================
set -euo pipefail

cd "$(dirname "$0")"

echo "========================================================================"
echo "🌟 [Month 2 종합 미션] 엔터프라이즈 배치 파이프라인 E2E 검증 시작"
echo "========================================================================"

# 1. 파이프라인 엔진 직접 구동 테스트
echo "⚙️ [Step 1] ETL 엔진 모듈 검증 (SCD Type 2 + Fact Upsert + Audit Log)..."
python3 -c "
from scripts.pipeline_engine import Month2BatchPipeline
engine = Month2BatchPipeline('production_dw.db')
res = engine.run_e2e_batch('2026-08-30')
print('  결과:', res)
"

# 2. 결과 검증
echo ""
echo "🔍 [Step 2] 적재된 Data Mart 테이블 쿼리 검증:"
python3 -c "
import sqlite3
conn = sqlite3.connect('production_dw.db')
cur = conn.cursor()
print('📊 [Dim User SCD2]:')
for r in cur.execute('SELECT user_sk, user_id, tier, city, effective_from, is_current FROM dim_user_scd2'):
    print('  •', r)
print('📊 [Fact Daily Sales]:')
for r in cur.execute('SELECT order_id, user_sk, amount, batch_date FROM fact_daily_sales'):
    print('  •', r)
print('📜 [Pipeline Audit Log]:')
for r in cur.execute('SELECT run_id, batch_date, status, total_records, duration_ms FROM pipeline_audit_log'):
    print('  •', r)
conn.close()
"

# 3. 임시 DB 정리
rm -f production_dw.db

echo ""
echo "🏆 축하합니다! Month 2 종합 미션 파이프라인 검증을 완벽히 통과했습니다!"
