#!/usr/bin/env bash
# Week 04 Level 2 과제: 단일 단계 vs Multi-stage 이미지 용량 비교
# 실행 (week-04-docker-month1-mission 폴더 기준): bash exercises/solutions/ex2_multistage/compare_sizes.sh
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
CTX="${HERE}/../../../level-02-dockerfile-optimization/01_multistage_build"

docker build -q -f "${HERE}/Dockerfile.single" -t de-etl:single "${CTX}" > /dev/null
docker build -q -f "${HERE}/Dockerfile" -t de-etl:multistage "${CTX}" > /dev/null
docker images de-etl --format "table {{.Repository}}\t{{.Tag}}\t{{.Size}}"

SINGLE=$(docker image inspect de-etl:single --format '{{.Size}}')
MULTI=$(docker image inspect de-etl:multistage --format '{{.Size}}')
echo "📉 절감률: $(( (SINGLE - MULTI) * 100 / SINGLE ))%"
docker rmi de-etl:single de-etl:multistage > /dev/null
