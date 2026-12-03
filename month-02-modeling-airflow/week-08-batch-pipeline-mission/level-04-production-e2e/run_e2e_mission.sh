#!/usr/bin/env bash
# ==============================================================================
# Month 2 종합 미션: 실제 Airflow + PostgreSQL DW 기반 E2E 파이프라인 검증
#
# 이 스크립트는 흉내가 아니라 실제 Apache Airflow DAG 를 실제 PostgreSQL DW 를 대상으로
# 스케줄러 없이 end-to-end 실행(`airflow dags test`)하고, 적재 결과/감사 로그를 조회합니다.
#
# 사전 준비:
#   python3 -m venv .venv && source .venv/bin/activate
#   pip install -r ../requirements.txt \
#     --constraint "https://raw.githubusercontent.com/apache/airflow/constraints-2.9.3/constraints-3.12.txt"
# ==============================================================================
set -euo pipefail
cd "$(dirname "$0")"

BATCH_DATE="${1:-2026-08-30}"
export MONTH2_PG_DSN="host=localhost port=5435 dbname=analytics_dw user=de_user password=de_password123"

echo "========================================================================"
echo "🌟 [Month 2 종합 미션] Airflow + PostgreSQL DW E2E 검증 (batch=${BATCH_DATE})"
echo "========================================================================"

# 1) PostgreSQL DW 기동 (독립 프로젝트/포트로 사이드 이펙트 방지)
echo "⚙️ [Step 1] PostgreSQL DW 컨테이너 기동 (port 5435)..."
docker compose -p airflow_month2 up -d
until docker exec month2_dw_postgres pg_isready -U de_user -d analytics_dw >/dev/null 2>&1; do sleep 1; done
echo "  ✅ PostgreSQL 준비 완료"

# 2) 임시 AIRFLOW_HOME + 메타DB 부트스트랩
export AIRFLOW_HOME="$(pwd)/.airflow_home"
export AIRFLOW__CORE__LOAD_EXAMPLES=False
export AIRFLOW__CORE__DAGS_FOLDER="$(pwd)/dags"
export AIRFLOW__LOGGING__BASE_LOG_FOLDER="${AIRFLOW_HOME}/logs"
echo "⚙️ [Step 2] Airflow 메타DB 초기화..."
airflow db migrate >/dev/null 2>&1

# 3) DAG 파싱 오류 0건 확인
echo "🔍 [Step 3] DAG import 오류 검사:"
airflow dags list-import-errors

# 4) 전체 DAG end-to-end 실행 (실제 Airflow DagRun)
echo "🚀 [Step 4] 파이프라인 end-to-end 실행 (airflow dags test):"
airflow dags test month2_enterprise_batch_pipeline "${BATCH_DATE}"

# 5) 적재 결과 및 감사 로그 조회
echo ""
echo "🔍 [Step 5] DW 적재 결과 검증:"
docker exec month2_dw_postgres psql -U de_user -d analytics_dw -c \
  "SELECT user_id, tier, city, is_current FROM dim_user_scd2 ORDER BY user_sk;"
docker exec month2_dw_postgres psql -U de_user -d analytics_dw -c \
  "SELECT order_id, user_id, amount, batch_date FROM fact_daily_sales ORDER BY order_id;"
docker exec month2_dw_postgres psql -U de_user -d analytics_dw -c \
  "SELECT run_id, batch_date, status, total_records FROM pipeline_audit_log ORDER BY created_at DESC LIMIT 5;"

echo ""
echo "🏆 Month 2 종합 미션 E2E 검증 완료!"
echo "   (정리: docker compose -p airflow_month2 down  /  rm -rf .airflow_home)"
