#!/usr/bin/env bash
# ==============================================================================
# Level 1 - 실습 02: 커스텀 Dockerfile 빌드 및 실행 스크립트
# ==============================================================================
set -euo pipefail

IMAGE_NAME="de-python-processor:1.0"
CONTAINER_NAME="de-python-processor-run"

# 스크립트 위치로 이동
cd "$(dirname "$0")"

echo "=========================================================="
echo "🔨 [Step 1] Dockerfile 빌드 (Image Name: ${IMAGE_NAME})"
echo "=========================================================="
docker build -t "${IMAGE_NAME}" .

echo ""
echo "=========================================================="
echo "🔍 [Step 2] 빌드된 이미지 정보 및 크기 확인"
echo "=========================================================="
docker images "${IMAGE_NAME}" --format "table {{.Repository}}\t{{.Tag}}\t{{.Size}}\t{{.CreatedAt}}"

echo ""
echo "=========================================================="
echo "🚀 [Step 3] 컨테이너 실행 (환경변수 주입)"
echo "=========================================================="
docker run --rm \
    --name "${CONTAINER_NAME}" \
    -e APP_ENV="production" \
    -e BATCH_DATE="2026-08-30" \
    "${IMAGE_NAME}"

echo ""
echo "🎉 Level 1 - 02 실습 완료!"
