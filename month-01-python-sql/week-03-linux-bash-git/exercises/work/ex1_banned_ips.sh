#!/usr/bin/env bash
# Week 03 Exercise 1 작업 파일
# 웹로그에서 IP별 접속 횟수를 구한 뒤, 3회 이상 접속한 IP만 banned_ips.txt 에 한 줄에 하나씩 저장하는
# 파이프라인 1줄 명령어를 작성하세요.
# 채점: python3 exercises/check.py ex1   (채점기가 샘플 로그 파일 경로를 $1 로 넘겨줍니다)
set -euo pipefail
LOG_FILE="${1:-access_sample.log}"

# TODO: 아래 줄을 파이프라인으로 바꾸세요
: > banned_ips.txt
