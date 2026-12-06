#!/usr/bin/env bash
# ==============================================================================
# Level 2-1: 프로덕션급 에러 핸들링 및 자원 정리(Trap)
# [Week 03 Exercise 2 정답] 존재하지 않는 명령어 호출 → ERR trap 으로 원인 출력 → EXIT trap 으로 정리
# 사용 기술: set -euo pipefail, trap, EXIT/ERR 핸들러
# 설명: 스크립트 도중 에러가 발생하더라도 임시 파일/자원을 반드시 정리(Cleanup)합니다.
# ==============================================================================
set -euo pipefail

# 임시 작업 디렉토리 생성
TMP_DIR=$(mktemp -d -t pipeline_tmp_XXXXXX)
LOG_FILE="${TMP_DIR}/pipeline.log"

# 자원 정리 함수 (스크립트 종료 시 무조건 실행됨)
cleanup() {
    local exit_code=$?
    echo ""
    echo "=========================================="
    if [ "${exit_code}" -eq 0 ]; then
        echo "🎉 [CLEANUP] 파이프라인이 성공적으로 완료되었습니다."
    else
        echo "🚨 [CLEANUP] 파이프라인이 에러(코드: ${exit_code})로 중단되었습니다!"
    fi
    echo "🧹 [CLEANUP] 임시 디렉토리를 정리합니다: ${TMP_DIR}"
    rm -rf "${TMP_DIR}"
    echo "=========================================="
}

# EXIT 시그널(정상 종료 및 비정상 종료 모두)에 cleanup 등록
trap cleanup EXIT

# ERR 시그널: 실패한 명령어와 줄 번호를 기록 (EXIT trap 보다 먼저 실행됨)
trap 'echo "[$(date '"'"'+%Y-%m-%d %H:%M:%S'"'"')] [ERROR] ${LINENO}번째 줄에서 명령 실패: ${BASH_COMMAND}" >&2' ERR

log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] [INFO] $1" | tee -a "${LOG_FILE}"
}

error() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] [ERROR] $1" | tee -a "${LOG_FILE}" >&2
}

# === 메인 파이프라인 실행 로직 ===
log "1. 파이프라인 초기화 완료 (작업 공간: ${TMP_DIR})"

# 임시 데이터 파일 생성
echo "id,name,value" > "${TMP_DIR}/data.csv"
echo "1,alice,100" >> "${TMP_DIR}/data.csv"
echo "2,bob,200" >> "${TMP_DIR}/data.csv"
log "2. 임시 데이터 2건 생성 완료"

# 의도적인 유효성 검사
ROW_COUNT=$(wc -l < "${TMP_DIR}/data.csv" | tr -d ' ')
if [ "${ROW_COUNT}" -lt 2 ]; then
    error "데이터 건수가 부족합니다. (최소 2건 필요)"
    exit 1
fi
log "3. 데이터 유효성 검증 성공 (총 ${ROW_COUNT}줄)"

# 과제: 존재하지 않는 명령어 호출 → set -e 로 즉시 중단되고 trap 이 동작하는지 검증
log "4. 존재하지 않는 명령어 호출 시도 (의도적 실패)"
not_a_real_command_for_trap_test --input "${TMP_DIR}/data.csv"

# 아래 줄은 실행되지 않아야 합니다
log "5. 최종 가공 완료!"
