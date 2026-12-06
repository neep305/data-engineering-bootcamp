#!/usr/bin/env bash
# Week 04 Level 1 과제 정답: 호스트 ./logs ↔ 컨테이너 /app/logs 바인드 마운트
# 컨테이너가 1초마다 로그를 쓰는 동안 호스트에서 같은 파일이 실시간으로 늘어나는 것을 확인합니다.
set -euo pipefail

mkdir -p ./logs
LOG_FILE="./logs/pipeline.log"
: > "${LOG_FILE}"

# --user: 컨테이너가 호스트 사용자 UID/GID 로 파일을 만들게 하여, 호스트에서 root 소유 파일이 생기는 문제를 방지
docker run -d --name de_bind_mount_demo \
    --user "$(id -u):$(id -g)" \
    -v "$(pwd)/logs:/app/logs" \
    alpine:latest \
    sh -c 'for i in 1 2 3 4 5; do echo "$(date -Iseconds) [INFO] batch step ${i}/5 done" >> /app/logs/pipeline.log; sleep 1; done' > /dev/null
trap 'docker rm -f de_bind_mount_demo > /dev/null 2>&1 || true' EXIT

echo "👀 호스트에서 로그 파일을 실시간으로 관찰합니다 (${LOG_FILE})"
for _ in 1 2 3; do
    sleep 1.5
    echo "--- 호스트에서 본 줄 수: $(wc -l < "${LOG_FILE}" | tr -d ' ')"
done
docker wait de_bind_mount_demo > /dev/null
echo "✅ 최종 로그 (컨테이너 종료 후에도 호스트에 남음):"
cat "${LOG_FILE}"
