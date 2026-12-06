#!/usr/bin/env bash
# Week 03 Exercise 1 정답: IP별 접속 횟수 집계 후 3회 이상 IP만 banned_ips.txt 에 저장
# 사용법: bash ex1_banned_ips.sh [로그파일=access_sample.log]
set -euo pipefail
LOG_FILE="${1:-access_sample.log}"

# 한 줄 파이프라인: IP 추출 → 정렬 → 빈도 집계 → 3회 이상만 IP 출력 → 저장
awk '{print $1}' "${LOG_FILE}" | sort | uniq -c | awk '$1 >= 3 {print $2}' > banned_ips.txt

# 대안 (awk 단독, 정렬 불필요):
#   awk '{c[$1]++} END {for (ip in c) if (c[ip] >= 3) print ip}' "${LOG_FILE}" > banned_ips.txt
echo "🚫 차단 대상 IP $(wc -l < banned_ips.txt | tr -d ' ')개 저장: banned_ips.txt"
