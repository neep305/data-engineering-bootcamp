#!/usr/bin/env bash
# ==============================================================================
# Level 2-3: 로그 보관 주기(Retention) 관리 및 자동 압축/삭제
# 사용 기술: find, gzip, date, xargs, rm
# 설명: 오래된 로그 파일을 압축(.gz)하고, 보관 기간이 만료된 파일은 안전하게 삭제합니다.
# ==============================================================================
set -euo pipefail

LOG_DIR="./mock_logs"
mkdir -p "${LOG_DIR}"

echo "=== 1. 시뮬레이션용 더미 로그 파일 생성 ==="
# 오늘 로그 (유지)
touch "${LOG_DIR}/app_$(date '+%Y%m%d').log"
# 3일 전 로그 (압축 대상)
touch -t 202608270000 "${LOG_DIR}/app_20260827.log"
# 10일 전 로그 (삭제 대상)
touch -t 202608200000 "${LOG_DIR}/app_20260820.log.gz"

echo "현재 로그 디렉토리 상태:"
ls -l "${LOG_DIR}"
echo ""

echo "=== 2. 생성된 지 2일 이상 된 .log 파일 gzip 압축 ==="
# 2일 이상 된 .log 파일을 찾아 압축
find "${LOG_DIR}" -name "*.log" -mtime +1 -exec gzip -v {} \;
echo "압축 후 상태:"
ls -l "${LOG_DIR}"
echo ""

echo "=== 3. 생성된 지 7일 이상 된 .gz 압축 파일 영구 삭제 ==="
# 7일 이상 된 .gz 파일을 찾아 삭제
find "${LOG_DIR}" -name "*.log.gz" -mtime +6 -exec rm -v {} \;
echo "최종 정리 후 상태:"
ls -l "${LOG_DIR}"
echo ""

echo "=== 4. 테스트 디렉토리 정리 ==="
rm -rf "${LOG_DIR}"
echo "✅ Level 2-3 완료!"
