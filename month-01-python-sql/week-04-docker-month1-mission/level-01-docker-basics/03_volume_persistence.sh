#!/usr/bin/env bash
# ==============================================================================
# Level 1 - 실습 03: Docker Volume & Bind Mount 데이터 영속성 실습
# ==============================================================================
# 설명:
#   1. 컨테이너는 기본적으로 무상태(Stateless)이므로 컨테이너 삭제 시 내부 데이터가 날아갑니다.
#   2. Named Volume을 생성하여 첫 번째 컨테이너가 데이터 파일을 기록합니다.
#   3. 첫 번째 컨테이너를 강제 삭제(docker rm -f)한 뒤, 두 번째 컨테이너가 동일 볼륨을 마운트하여
#      데이터가 그대로 보존되어 있음을 증명합니다.
#   4. Host 디렉토리와 직접 연결하는 Bind Mount(-v /host/path:/container/path)도 함께 실습합니다.
# ==============================================================================

set -euo pipefail

VOLUME_NAME="de_demo_shared_volume"
LOCAL_DATA_DIR="$(pwd)/local_pipeline_data"

echo "=========================================================="
echo "💾 [Step 1] Docker Named Volume 생성 및 검증"
echo "=========================================================="
docker volume create "${VOLUME_NAME}" > /dev/null
echo "✅ Named Volume 생성 완료: ${VOLUME_NAME}"
docker volume ls --filter "name=${VOLUME_NAME}"

echo ""
echo "=========================================================="
echo "✍️ [Step 2] 컨테이너 1: 볼륨에 파이프라인 집계 결과 파일 저장"
echo "=========================================================="
docker run --rm \
    -v "${VOLUME_NAME}:/data/output" \
    alpine:latest \
    sh -c 'echo "timestamp,status,record_count" > /data/output/batch_result.csv && \
           echo "2026-08-30T16:00:00,SUCCESS,150000" >> /data/output/batch_result.csv && \
           echo "✅ [컨테이너 1] 볼륨 내 /data/output/batch_result.csv 생성 완료!"'

echo ""
echo "=========================================================="
echo "📖 [Step 3] 컨테이너 2: 볼륨을 마운트하여 이전 컨테이너의 데이터 읽기"
echo "=========================================================="
echo "👀 [컨테이너 2] 볼륨 데이터 조회:"
docker run --rm \
    -v "${VOLUME_NAME}:/mnt/analytics" \
    alpine:latest \
    cat /mnt/analytics/batch_result.csv

echo ""
echo "=========================================================="
echo "🔗 [Step 4] Host Bind Mount 실습 (Host 디렉토리 <-> Container)"
echo "=========================================================="
mkdir -p "${LOCAL_DATA_DIR}"

# 호스트 디렉토리를 컨테이너에 마운트하여 파일 생성
docker run --rm \
    -v "${LOCAL_DATA_DIR}:/host_shared" \
    alpine:latest \
    sh -c 'echo "Host와 실시간 동기화되는 로그 파일" > /host_shared/container_sync.log'

echo "📁 호스트 머신 로컬 경로 확인 (${LOCAL_DATA_DIR}):"
ls -la "${LOCAL_DATA_DIR}"
cat "${LOCAL_DATA_DIR}/container_sync.log"

echo ""
echo "=========================================================="
echo "🧹 [Step 5] 실습 자원 정리"
echo "=========================================================="
rm -rf "${LOCAL_DATA_DIR}"
docker volume rm "${VOLUME_NAME}" > /dev/null
echo "✅ 임시 로컬 디렉토리 및 Named Volume이 안전하게 삭제되었습니다."
echo "🎉 Level 1 - 03 실습 완료!"
