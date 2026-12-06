#!/usr/bin/env bash
# Week 04 Level 1 과제 작업 파일
# 03_volume_persistence.sh 를 참고하여 호스트의 ./logs 디렉토리를 컨테이너의 /app/logs 에 바인드 마운트하고,
# 컨테이너가 /app/logs 에 쓴 로그가 호스트 ./logs 에 실시간으로 나타나는지 확인하는 스크립트를 작성하세요.
# 채점: python3 exercises/check.py ex1
set -euo pipefail

mkdir -p ./logs
# TODO: docker run ... 을 작성하세요
