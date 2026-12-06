#!/usr/bin/env bash
# ==============================================================================
# Level 4-3: 원자적 파일 교체(Atomic Replacement) 및 Lock 기반 중복 실행 방지
# [Week 03 Exercise 4 정답] 두 터미널 동시 실행을 재현할 수 있도록 HOLD_SECONDS(락 유지 시간)와 LOCK_DIR 오버라이드 추가
#   터미널 1: HOLD_SECONDS=10 bash 03_safe_file_ingestion.sh
#   터미널 2: bash 03_safe_file_ingestion.sh   # → 즉시 '이미 다른 파이프라인 프로세스가 실행 중입니다' 로 중단
# 사용 기술: mkdir 기반 락(Lockfile), mv (Atomic rename), trap
# 설명: 동일 파이프라인의 중복 실행(Race Condition)을 방지하고, 쓰기 도중 실패해도 원본이 유지되도록 임시 파일에서 원자적으로 교체합니다.
# ==============================================================================
set -euo pipefail

LOCK_DIR="${LOCK_DIR:-/tmp/pipeline_ingest.lock}"
HOLD_SECONDS="${HOLD_SECONDS:-0}"   # 동시 실행 실험용: 락을 잡은 채 대기할 시간(초)
PROD_DATA_FILE="./current_active_dataset.csv"
TMP_NEW_FILE="./current_active_dataset.csv.tmp.$$"

# 1. 원자적 락 획득 (mkdir은 OS 수준에서 원자적으로 성공/실패 판정됨)
if ! mkdir "${LOCK_DIR}" 2>/dev/null; then
    echo "🚨 [중복 실행 방지] 이미 다른 파이프라인 프로세스가 실행 중입니다. (Lock: ${LOCK_DIR})"
    exit 1
fi

# 종료 시 락 해제 및 임시 파일 정리 등록
release_lock() {
    rm -rf "${LOCK_DIR}" "${TMP_NEW_FILE}"
    echo "🧹 [LOCK RELEASE] 락 디렉토리 및 임시 파일이 정리되었습니다."
}
trap release_lock EXIT

echo "=== 1. 락 획득 완료 (PID: $$) ==="
echo "기존 활성 데이터 파일 상태 확인..."
if [ ! -f "${PROD_DATA_FILE}" ]; then
    echo "old_id,status" > "${PROD_DATA_FILE}"
    echo "1,legacy" >> "${PROD_DATA_FILE}"
fi
echo "기존 데이터:"
cat "${PROD_DATA_FILE}"
echo ""

if [ "${HOLD_SECONDS}" -gt 0 ]; then
    echo "⏳ 락을 ${HOLD_SECONDS}초 동안 유지합니다. 다른 터미널에서 이 스크립트를 실행해 보세요."
    sleep "${HOLD_SECONDS}"
fi

echo "=== 2. 임시 파일에 신규 데이터 작성 (안전 쓰기) ==="
# 직접 원본 파일에 쓰지 않고 임시 파일에 작성하여, 쓰기 도중 에러가 나도 기존 파일 보존
echo "new_id,status" > "${TMP_NEW_FILE}"
echo "100,active" >> "${TMP_NEW_FILE}"
echo "200,active" >> "${TMP_NEW_FILE}"
echo "✅ 임시 파일 작성 완료: ${TMP_NEW_FILE}"
echo ""

echo "=== 3. 원자적 파일 교체 (Atomic Rename: mv) ==="
# POSIX mv 명령어는 동일 파일시스템 내에서 원자적으로 작동하므로 다운타임 없이 교체됨
mv "${TMP_NEW_FILE}" "${PROD_DATA_FILE}"
echo "✅ 데이터셋이 원자적으로 최신 버전으로 교체되었습니다!"
echo "교체 후 최신 데이터:"
cat "${PROD_DATA_FILE}"
echo ""

# 정리
rm -f "${PROD_DATA_FILE}"
echo "✅ Level 4-3 완료!"
