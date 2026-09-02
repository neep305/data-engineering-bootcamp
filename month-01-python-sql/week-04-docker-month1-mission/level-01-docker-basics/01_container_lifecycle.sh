#!/usr/bin/env bash
# ==============================================================================
# Level 1 - 실습 01: Docker 컨테이너 기본 생명주기 (Lifecycle) 자동화 실습
# ==============================================================================
# 설명:
#   1. Nginx 경량 웹서버 이미지를 백그라운드(-d)로 실행하고 포트 포워딩(-p)을 설정합니다.
#   2. 환경변수(-e) 주입, 컨테이너 상태(ps), 실시간 로그(logs) 조회를 실습합니다.
#   3. 컨테이너 내부 쉘 명령 실행(exec) 및 안전한 중지/삭제(stop/rm) 과정을 시뮬레이션합니다.
# ==============================================================================

set -euo pipefail

CONTAINER_NAME="de_level01_nginx_demo"
PORT="8888"

echo "=========================================================="
echo "🚀 [Step 1] Docker 설치 및 데몬 실행 상태 점검"
echo "=========================================================="
if ! command -v docker &> /dev/null; then
    echo "❌ Docker가 설치되어 있지 않습니다. Docker를 설치 후 다시 실행해주세요."
    exit 1
fi

echo "✅ Docker CLI 감지 완료: $(docker --version)"

echo ""
echo "=========================================================="
echo "📦 [Step 2] 컨테이너 기동 (백그라운드, 포트 포워딩, 환경변수)"
echo "=========================================================="
# 기존 동일 이름 컨테이너가 있다면 정리
docker rm -f "${CONTAINER_NAME}" 2>/dev/null || true

# alpine 기반 경량 웹서버 컨테이너 실행
docker run -d \
    --name "${CONTAINER_NAME}" \
    -p "${PORT}:80" \
    -e APP_ENV="practice" \
    -e DE_STUDENT="Jason" \
    nginx:alpine

echo "✅ 컨테이너 '${CONTAINER_NAME}' 기동 완료 (Host Port: ${PORT} -> Container Port: 80)"

echo ""
echo "=========================================================="
echo "🔍 [Step 3] 컨테이너 상태 및 환경변수 검증"
echo "=========================================================="
docker ps --filter "name=${CONTAINER_NAME}" --format "table {{.ID}}\t{{.Names}}\t{{.Status}}\t{{.Ports}}"

echo ""
echo "📋 컨테이너 내부 환경변수 확인 (docker exec):"
docker exec "${CONTAINER_NAME}" env | grep -E "APP_ENV|DE_STUDENT"

echo ""
echo "=========================================================="
echo "🌐 [Step 4] 로컬 HTTP 요청 테스트"
echo "=========================================================="
sleep 1
if command -v curl &> /dev/null; then
    echo "📡 http://localhost:${PORT} 호출 결과:"
    curl -I "http://localhost:${PORT}" | head -n 5
else
    echo "ℹ️ curl이 없어 HTTP 테스트를 건너뜁니다."
fi

echo ""
echo "=========================================================="
echo "📜 [Step 5] 컨테이너 접근 로그 확인 (docker logs)"
echo "=========================================================="
docker logs --tail 5 "${CONTAINER_NAME}"

echo ""
echo "=========================================================="
echo "🧹 [Step 6] 리소스 정리 (Graceful Stop & Remove)"
echo "=========================================================="
docker stop "${CONTAINER_NAME}"
docker rm "${CONTAINER_NAME}"
echo "✅ 컨테이너 '${CONTAINER_NAME}'가 성공적으로 중지 및 삭제되었습니다."
echo "🎉 Level 1 - 01 실습 완료!"
