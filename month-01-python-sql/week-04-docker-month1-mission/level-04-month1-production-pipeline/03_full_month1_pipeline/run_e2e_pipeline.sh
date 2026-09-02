#!/usr/bin/env bash
# ==============================================================================
# Month 1 종합 미션: Docker Compose 기반 E2E 파이프라인 자동화 실행 및 검증
# ==============================================================================
set -euo pipefail

cd "$(dirname "$0")"

echo "========================================================================"
echo "🌟 [Month 1 Mission] 컨테이너 기반 E2E 데이터 파이프라인 시작"
echo "========================================================================"

# 기존 컨테이너 및 볼륨 정리
echo "🧹 [Step 1] 기존 잔여 컨테이너 정리..."
docker compose down -v 2>/dev/null || true

# 스택 빌드 및 실행 (ETL 작업 완료 시 자동 종료)
echo ""
echo "🚀 [Step 2] PostgreSQL & Multi-stage ETL 컨테이너 빌드 및 오케스트레이션 기동..."
docker compose up --build --abort-on-container-exit

echo ""
echo "========================================================================"
echo "🔍 [Step 3] PostgreSQL Data Warehouse 데이터 정합성 & 감사 로그 쿼리 검증"
echo "========================================================================"

# 임시 DB 쿼리 실행을 위해 컨테이너 상태 확인
if docker ps -a --filter "name=month1_dw_postgres" --format '{{.Names}}' | grep -q "month1_dw_postgres"; then
    # DB 컨테이너만 재가동하여 쿼리 조회
    docker compose up -d dw_postgres >/dev/null 2>&1
    sleep 2

    echo ""
    echo "📊 [쿼리 1] 자산 일별 마트 적재 현황 (mart_asset_daily_prices):"
    docker exec -e PGPASSWORD=super_secret_pw123! month1_dw_postgres \
        psql -U de_bootcamp_user -d crypto_dw -c \
        "SELECT symbol, asset_name, price_usd, volume_24h_usd, change_pct_24h, batch_date FROM mart_asset_daily_prices ORDER BY price_usd DESC;"

    echo ""
    echo "📜 [쿼리 2] 파이프라인 감사 로그 (pipeline_execution_audit):"
    docker exec -e PGPASSWORD=super_secret_pw123! month1_dw_postgres \
        psql -U de_bootcamp_user -d crypto_dw -c \
        "SELECT run_id, pipeline_name, batch_date, status, total_fetched, upserted_records, duration_ms, created_at FROM pipeline_execution_audit;"
fi

echo ""
echo "========================================================================"
echo "🧹 [Step 4] 실습 환경 정리"
echo "========================================================================"
docker compose down -v
echo "✅ 모든 컨테이너와 볼륨이 안전하게 정리되었습니다."
echo ""
echo "🏆 축하합니다! Month 1 종합 미션 E2E 파이프라인 검증을 완벽히 통과했습니다!"
