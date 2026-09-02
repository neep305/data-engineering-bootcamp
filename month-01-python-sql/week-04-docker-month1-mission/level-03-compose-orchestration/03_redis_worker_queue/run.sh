#!/usr/bin/env bash
# ==============================================================================
# Level 3 - 실습 03: Redis + Producer + Worker 비동기 큐 파이프라인
# ==============================================================================
set -euo pipefail

cd "$(dirname "$0")"

echo "=========================================================="
echo "🚀 [Step 1] Redis + Worker + Producer 스택 빌드 및 실행"
echo "=========================================================="
docker compose down -v 2>/dev/null || true
docker compose up --build --abort-on-container-exit

echo ""
echo "=========================================================="
echo "🧹 [Step 2] 스택 자원 정리"
echo "=========================================================="
docker compose down -v
echo "🎉 Level 3 - 03 실습 완료!"
