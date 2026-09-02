#!/usr/bin/env bash
# ==============================================================================
# Level 3-2: Cron 기반 파이프라인 헬스체크 및 웹훅 알림 시뮬레이션
# 사용 기술: curl, crontab 구문, JSON 알림 페이로드 생성
# 설명: 주요 데이터 소스 엔드포인트의 응답 상태를 점검하고 장애 시 알림을 발송합니다.
# ==============================================================================
set -euo pipefail

TARGET_URL="https://jsonplaceholder.typicode.com/posts/1"
TIMEOUT_SEC=5

send_alert() {
    local status_msg="$1"
    echo "📢 [ALARM] 웹훅 알림 발송 시뮬레이션:"
    echo "   Payload: {\"text\": \"🚨 데이터 파이프라인 경보: ${status_msg}\"}"
}

echo "=== 1. 데이터 소스 헬스체크 실행 (${TARGET_URL}) ==="
# HTTP 상태 코드만 추출
HTTP_STATUS=$(curl -s -o /dev/null -w "%{http_code}" --max-time "${TIMEOUT_SEC}" "${TARGET_URL}" || echo "000")

echo "수신된 HTTP 응답 코드: ${HTTP_STATUS}"
echo ""

echo "=== 2. 상태 판정 및 알림 분기 ==="
if [ "${HTTP_STATUS}" -eq 200 ]; then
    echo "✅ [정상] 데이터 소스가 정상 동작 중입니다. (Status: 200)"
else
    echo "🚨 [오류] 데이터 소스 응답 비정상! (Status: ${HTTP_STATUS})"
    send_alert "데이터 소스 엔드포인트 접근 불가 (HTTP Status: ${HTTP_STATUS})"
fi
echo ""

echo "=== 3. Cron 등록 예시 가이드 ==="
echo "이 스크립트를 매 10분마다 실행하려면 'crontab -e'에 아래 내용을 등록합니다:"
echo "*/10 * * * * $(pwd)/02_cron_healthcheck.sh >> /var/log/pipeline_health.log 2>&1"
echo ""
echo "✅ Level 3-2 완료!"
