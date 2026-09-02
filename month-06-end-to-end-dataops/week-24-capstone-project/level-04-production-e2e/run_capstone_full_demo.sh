#!/usr/bin/env bash
# ==============================================================================
# Week 24 최종 캡스톤 프로젝트: End-to-End Enterprise Data Platform 자동 시연
# ==============================================================================
set -euo pipefail

cd "$(dirname "$0")"

echo "========================================================================"
echo "🏆 [Week 24 최종 캡스톤] End-to-End Enterprise Data Platform 가동"
echo "========================================================================"

# 1. 캡스톤 E2E 파이프라인 구동
echo "⚙️ [Step 1] 전체 6개월 스택 집대성 마스터 파이프라인 구동..."
python3 -c "
from scripts.capstone_master_pipeline import CapstoneProductionMasterPipeline

pipeline = CapstoneProductionMasterPipeline('capstone_enterprise_lakehouse.db')
events = [
    {'event_id': 'CP-01', 'user_id': 'VIP_101', 'event_type': 'PAYMENT', 'amount': 150000, 'event_time': '2026-08-30T10:00:00'},
    {'event_id': 'CP-02', 'user_id': 'USR_202', 'event_type': 'PAYMENT', 'amount': 45000, 'event_time': '2026-08-30T10:05:00'},
    {'event_id': 'CP-03', 'user_id': 'VIP_101', 'event_type': 'PAYMENT', 'amount': 80000, 'event_time': '2026-08-30T11:00:00'}
]

res = pipeline.execute_e2e_flow(events)
pipeline.close()
print('  파이프라인 실행 결과:', res)
"

# 2. 결과 검증
echo ""
echo "🔍 [Step 2] 최종 골드(Gold) 데이터 마트 조회 및 서빙 검증:"
python3 -c "
import sqlite3
conn = sqlite3.connect('capstone_enterprise_lakehouse.db')
cur = conn.cursor()
print('📊 [gold_rfm_customer_mart]:')
print(f'  {\"User ID\":<12} | {\"Total Spend\":<15} | {\"Orders\":<8} | {\"Tier\":<10}')
print('  ' + '-' * 52)
for r in cur.execute('SELECT user_id, total_spend, order_count, customer_tier FROM gold_rfm_customer_mart'):
    print(f'  {r[0]:<12} | {r[1]:<15,} | {r[2]:<8} | {r[3]:<10}')
conn.close()
"

# 3. 임시 DB 정리
rm -f capstone_enterprise_lakehouse.db

echo ""
echo "========================================================================"
echo "🎓 축하합니다! 6개월 데이터 엔지니어링 전체 부트캠프를 수료하셨습니다!"
echo "   이제 실무 투입 및 기술 면접에 당당히 도전할 준비가 완료되었습니다!"
echo "========================================================================"
