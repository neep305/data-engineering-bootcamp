#!/usr/bin/env bash
# ==============================================================================
# Month 3 종합 미션: Cloud ELT Data Pipeline E2E 자동 실행 및 검증
# ==============================================================================
set -euo pipefail

cd "$(dirname "$0")"

echo "========================================================================"
echo "🌟 [Month 3 종합 미션] Cloud ELT Data Pipeline E2E 검증 시작"
echo "========================================================================"

# 1. Cloud ELT 파이프라인 엔진 구동
echo "⚙️ [Step 1] Cloud ELT 파이프라인 구동 (S3 Ingestion -> dbt Mart -> Quality Gate)..."
python3 -c "
from scripts.cloud_elt_pipeline import CloudELTPipeline
pipeline = CloudELTPipeline('cloud_dw.db')
res = pipeline.run_e2e_elt()
print('  결과:', res)
"

# 2. 결과 검증
echo ""
echo "🔍 [Step 2] 적재된 Cloud DW Mart 테이블 쿼리 검증:"
python3 -c "
import sqlite3
conn = sqlite3.connect('cloud_dw.db')
cur = conn.cursor()
print('📊 [fct_daily_country_revenue]:')
for r in cur.execute('SELECT sale_date, country, total_orders, total_revenue_usd FROM fct_daily_country_revenue'):
    print('  •', r)
conn.close()
"

# 3. 임시 DB 정리
rm -f cloud_dw.db

echo ""
echo "🏆 축하합니다! Month 3 종합 미션 (Cloud DW + dbt ELT)을 완벽히 통과했습니다!"
