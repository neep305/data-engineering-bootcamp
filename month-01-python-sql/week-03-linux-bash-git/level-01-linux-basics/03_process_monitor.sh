#!/usr/bin/env bash
# ==============================================================================
# Level 1-3: 백그라운드 프로세스 실행 및 리소스 모니터링
# 사용 기술: &, nohup, ps, kill, pgrep, wait
# 설명: 오래 걸리는 데이터 파이프라인 작업을 백그라운드로 실행하고 PID로 추적/종료합니다.
# ==============================================================================
set -euo pipefail

echo "=== 1. 백그라운드 더미 데이터 추출 작업 시작 (3초 소요) ==="
# 백그라운드(&)로 실행되는 가상 작업
(
    echo "  [작업] 데이터 추출 진행 중... (1/3)"
    sleep 1
    echo "  [작업] 데이터 변환 진행 중... (2/3)"
    sleep 1
    echo "  [작업] 데이터 적재 완료! (3/3)"
) &

# 가장 최근 실행된 백그라운드 프로세스의 PID($!) 획득
BG_PID=$!
echo "✅ 백그라운드 프로세스 실행됨 (PID: ${BG_PID})"
echo ""

echo "=== 2. 프로세스 실행 상태 점검 ==="
if ps -p "${BG_PID}" > /dev/null 2>&1; then
    echo "✅ PID ${BG_PID}가 정상적으로 실행 중입니다."
    ps -fp "${BG_PID}" || ps -p "${BG_PID}" -o pid,stat,time,command
fi
echo ""

echo "=== 3. 백그라운드 작업 완료 대기 (wait) ==="
wait "${BG_PID}"
echo "✅ 백그라운드 작업이 정상 종료되었습니다."
echo ""

echo "=== 4. 타임아웃 강제 종료(SIGTERM) 시뮬레이션 ==="
echo "오래 걸리는 좀비 프로세스 시뮬레이션 (10초 슬립)..."
sleep 10 &
STUCK_PID=$!
echo "실행된 PID: ${STUCK_PID}"

echo "1초 대기 후 안전한 종료 시그널(SIGTERM / 15) 전송..."
sleep 1
kill -15 "${STUCK_PID}" 2>/dev/null || true

# 종료 확인
if ! ps -p "${STUCK_PID}" > /dev/null 2>&1; then
    echo "✅ PID ${STUCK_PID}가 안전하게 종료되었습니다."
fi
echo "✅ Level 1-3 완료!"
