#!/usr/bin/env bash
# ==============================================================================
# Level 4-1: xargs를 활용한 대용량 파일 병렬 처리(Parallel Processing)
# 사용 기술: xargs -P (Parallel), gzip, md5
# 설명: 단일 스레드로 수십 분 걸리는 파일 압축/변환 작업을 CPU 코어 수에 맞게 병렬 분산 처리합니다.
# ==============================================================================
set -euo pipefail

WORK_DIR="./parallel_batch_jobs"
mkdir -p "${WORK_DIR}"

echo "=== 1. 시뮬레이션용 8개 파티션 데이터 파일 생성 ==="
for i in {1..8}; do
    echo "partition_${i},$(date +%s),data_payload_${i}" > "${WORK_DIR}/part_${i}.csv"
done
echo "생성된 파일 목록:"
ls -1 "${WORK_DIR}"
echo ""

# 개별 파일을 처리하는 워커 함수
process_file() {
    local file="$1"
    # 처리 시뮬레이션 (1초 대기 후 압축)
    gzip -f "${file}"
    echo "  ⚙️ [Worker PID: $$] 처리 완료: ${file}.gz"
}
export -f process_file

echo "=== 2. xargs -P 4 를 통한 4개 프로세스 병렬 압축 실행 ==="
START_TIME=$(date +%s)

# find 결과를 xargs로 넘겨 최대 4개 병렬 프로세스로 동시 실행
find "${WORK_DIR}" -name "part_*.csv" | xargs -n 1 -P 4 bash -c 'process_file "$@"' _

END_TIME=$(date +%s)
ELAPSED=$((END_TIME - START_TIME))

echo ""
echo "✅ 8개 파일 병렬 처리 완료! (소요 시간: ${ELAPSED}초)"
echo "결과 파일 확인:"
ls -lh "${WORK_DIR}"
echo ""

echo "=== 3. 테스트 디렉토리 정리 ==="
rm -rf "${WORK_DIR}"
echo "✅ Level 4-1 완료!"
