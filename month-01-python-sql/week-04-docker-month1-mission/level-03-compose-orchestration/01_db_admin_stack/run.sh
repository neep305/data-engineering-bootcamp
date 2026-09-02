#!/usr/bin/env bash
# ==============================================================================
# Level 3 - 실습 01: PostgreSQL + Adminer 스택 기동 및 Healthcheck 검증
# ==============================================================================
set -euo pipefail

cd "$(dirname "$0")"

echo "=========================================================="
echo "🚀 [Step 1] Docker Compose 스택 백그라운드 기동"
echo "=========================================================="
docker compose down -v 2>/dev/null || true
docker compose up -d

echo ""
echo "=========================================================="
echo "⏳ [Step 2] PostgreSQL Healthcheck 완료 대기"
echo "=========================================================="
until [ "$(docker inspect --format='{{json .State.Health.Status}}' de_postgres_stack 2>/dev/null)" = '"healthy"' ]; do
    echo "  DB 기동 중... (Healthcheck 대기)"
    sleep 2
done
echo "✅ PostgreSQL Healthcheck 상태: HEALTHY!"

echo ""
echo "=========================================================="
echo "🔍 [Step 3] 초기 테이블 및 적재 데이터 SQL 검증"
echo "=========================================================="
docker exec -e PGPASSWORD=de_password123 de_postgres_stack \
    psql -U de_user -d analytics_db -c "SELECT * FROM server_metrics;"

echo ""
echo "🌐 Adminer 웹 UI 접속 가능 주소: http://localhost:8080"
echo "   (시스템: PostgreSQL, 서버: dw_postgres, 사용자: de_user, 비밀번호: de_password123, DB: analytics_db)"

echo ""
echo "=========================================================="
echo "🧹 [Step 4] 스택 중지 및 정리"
echo "=========================================================="
docker compose down -v
echo "✅ Compose 스택 및 볼륨이 성공적으로 정리되었습니다."
echo "🎉 Level 3 - 01 실습 완료!"
