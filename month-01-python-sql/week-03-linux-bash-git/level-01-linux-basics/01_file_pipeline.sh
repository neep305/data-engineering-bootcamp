#!/usr/bin/env bash
# ==============================================================================
# Level 1-1: 웹 서버 로그 분석 및 텍스트 데이터 파이프라인
# 사용 기술: cat, grep, awk, sort, uniq, wc
# 설명: 샘플 액세스 로그를 생성하고, 상태 코드별 집계 및 트래픽 상위 IP를 추출합니다.
# ==============================================================================
set -euo pipefail

SAMPLE_LOG="access_sample.log"

echo "=== 1. 샘플 웹 액세스 로그 생성 ==="
cat << 'EOF' > "${SAMPLE_LOG}"
192.168.1.10 - - [30/Aug/2026:10:00:01 +0900] "GET /api/v1/products HTTP/1.1" 200 1024
192.168.1.11 - - [30/Aug/2026:10:00:02 +0900] "POST /api/v1/orders HTTP/1.1" 201 512
192.168.1.10 - - [30/Aug/2026:10:00:05 +0900] "GET /api/v1/products HTTP/1.1" 200 1024
192.168.1.12 - - [30/Aug/2026:10:00:10 +0900] "GET /api/v1/users HTTP/1.1" 403 128
192.168.1.10 - - [30/Aug/2026:10:00:15 +0900] "GET /api/v1/products HTTP/1.1" 500 256
192.168.1.13 - - [30/Aug/2026:10:00:20 +0900] "GET /api/v1/health HTTP/1.1" 200 64
192.168.1.11 - - [30/Aug/2026:10:00:25 +0900] "POST /api/v1/orders HTTP/1.1" 201 512
192.168.1.10 - - [30/Aug/2026:10:00:30 +0900] "GET /api/v1/products HTTP/1.1" 200 1024
EOF
echo "✅ 샘플 로그가 생성되었습니다: ${SAMPLE_LOG}"
echo ""

echo "=== 2. HTTP 상태 코드별 발생 횟수 분석 ==="
# 9번째 컬럼(HTTP Status Code) 추출 후 집계
awk '{print $9}' "${SAMPLE_LOG}" | sort | uniq -c | sort -nr
echo ""

echo "=== 3. 가장 많은 요청을 보낸 상위 IP 추출 ==="
# 1번째 컬럼(Client IP) 추출 후 카운팅
awk '{print $1}' "${SAMPLE_LOG}" | sort | uniq -c | sort -nr
echo ""

echo "=== 4. 5xx 서버 에러 로그 필터링 ==="
grep ' 5[0-9][0-9] ' "${SAMPLE_LOG}" || echo "5xx 에러 없음"
echo ""

echo "=== 5. 임시 로그 파일 정리 ==="
rm -f "${SAMPLE_LOG}"
echo "✅ 완료!"
