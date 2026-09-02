#!/usr/bin/env bash
# ==============================================================================
# Week 25 - Level 4: E2E Cloud Batch Pipeline 6대 테스트 시나리오 자동 검증 스크립트
# ==============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORK_DIR="/tmp/cloud_batch_e2e_demo"
DB_FILE="${WORK_DIR}/cloud_dw_e2e.db"
PIPELINE_SCRIPT="${SCRIPT_DIR}/scripts/cloud_batch_master_pipeline.py"

echo "=============================================================================="
echo "🚀 [Week 25 E2E Test] Cloud Historical & Incremental Batch Pipeline Verification"
echo "=============================================================================="

# 0. 초기화
rm -rf "${WORK_DIR}"
mkdir -p "${WORK_DIR}"

echo -e "\n📦 [Step 1] Cloud Storage 모의 데이터셋 생성 중..."
python3 -c "
import sys
sys.path.insert(0, '${SCRIPT_DIR}/../level-01-ingestion-design')
import importlib
gen_mod = importlib.import_module('02_dataset_generator')
gen = gen_mod.MockCloudDatasetGenerator('${WORK_DIR}')
gen.generate_historical_dataset(1000)
gen.generate_incremental_day1_dataset(100)
gen.generate_late_arriving_dataset()
gen.generate_corrupted_schema_drift_dataset()
"
echo "   ✅ Historical, Incremental, Late-Arriving, Corrupted 데이터셋 생성 완료."

echo -e "\n🔹 [Step 2 - Scenario 1] Historical Full-Load 실행..."
python3 "${PIPELINE_SCRIPT}" --mode historical --input "${WORK_DIR}/historical_2025.jsonl" --db "${DB_FILE}"

echo -e "\n🔹 [Step 3 - Scenario 2] Incremental Day 1 Delta 적재 실행..."
python3 "${PIPELINE_SCRIPT}" --mode incremental --input "${WORK_DIR}/incremental_2026_01_01.jsonl" --db "${DB_FILE}"

echo -e "\n🔹 [Step 4 - Scenario 3] Late-Arriving 과거 지연 데이터 적재 실행..."
python3 "${PIPELINE_SCRIPT}" --mode incremental --input "${WORK_DIR}/late_arriving_2026_01_02.jsonl" --db "${DB_FILE}"

echo -e "\n🔹 [Step 5 - Scenario 4] Historical Backfill 재실행 (멱등성 검증)..."
python3 "${PIPELINE_SCRIPT}" --mode backfill --input "${WORK_DIR}/historical_2025.jsonl" --start-date "2025-01-01" --end-date "2025-12-31" --db "${DB_FILE}"

echo -e "\n🔹 [Step 6 - Scenario 5] Schema Drift & Corrupted 오염 데이터 Ingestion 및 DLQ 격리..."
python3 "${PIPELINE_SCRIPT}" --mode incremental --input "${WORK_DIR}/corrupted_drift_dataset.jsonl" --db "${DB_FILE}"

echo -e "\n🔹 [Step 7] 최종 Production 상태 및 무결성 Assertion 검증..."
python3 -c "
import sqlite3

conn = sqlite3.connect('${DB_FILE}')
cur = conn.cursor()

# 1. DW 총 건수 검증 (1000 hist + 80 inc_inserts + 30 late + 10 valid_drift = 1120)
cur.execute('SELECT COUNT(*) FROM dw_fact_transactions')
dw_count = cur.fetchone()[0]
print(f'   - Final DW Row Count: {dw_count} (Expected: 1120)')
assert dw_count == 1120, f'Expected 1120 rows in DW, got {dw_count}'

# 2. Refunded 갱신 건수 검증
cur.execute(\"SELECT COUNT(*) FROM dw_fact_transactions WHERE status = 'REFUNDED'\")
refunded_count = cur.fetchone()[0]
print(f'   - Refunded Updated Count: {refunded_count} (Expected: 20)')
assert refunded_count == 20, f'Expected 20 refunded, got {refunded_count}'

# 3. DLQ 격리 건수 검증
cur.execute('SELECT COUNT(*) FROM dw_quarantine_dlq')
dlq_count = cur.fetchone()[0]
print(f'   - DLQ Quarantined Count: {dlq_count} (Expected: 3)')
assert dlq_count == 3, f'Expected 3 quarantined in DLQ, got {dlq_count}'

conn.close()
print('   ✅ All Invariants and Data Integrity Assertions Passed!')
"

echo -e "\n=============================================================================="
echo "🎉 [E2E SUCCESS] Week 25 Cloud Batch Pipeline 전체 6대 시나리오 테스트 완벽 통과!"
echo "=============================================================================="
