# Week 03 실습 과제 해설

## Level 1 - 차단 IP 목록 ([정답](./ex1_banned_ips.sh))
```bash
awk '{print $1}' access_sample.log | sort | uniq -c | awk '$1 >= 3 {print $2}' > banned_ips.txt
```
- `uniq -c`는 **인접한** 중복만 세므로 반드시 `sort`를 먼저 합니다.
- `grep -c 192.168.1.10`처럼 문자열 검색으로 세면 `192.168.1.100`까지 함께 세는 버그가 납니다. 컬럼 단위로 정확히 비교하세요.

## Level 2 - trap 검증 ([정답](./ex2_error_handling.sh))
- `set -e` 덕분에 없는 명령어(exit 127)에서 즉시 중단되고, `trap cleanup EXIT`가 실행되어 임시 디렉토리가 지워집니다.
- `trap '...' ERR`를 추가하면 **어느 줄의 어떤 명령**이 실패했는지(`$LINENO`, `$BASH_COMMAND`) 로그에 남길 수 있어 장애 분석이 빨라집니다.
- `cleanup` 안에서 `$?`를 가장 먼저 저장해야 실패 코드를 잃지 않습니다.

## Level 3 - Cron 식 ([정답](./ex3_crontab.txt))
```
0 0 * * * cd /opt/bootcamp/week-03-linux-bash-git/level-03-cron-automation-git && /bin/bash ./01_db_backup_pipeline.sh >> /tmp/backup.log 2>&1
```
- 경로는 본인 환경에 맞게 바꿉니다. cron은 로그인 셸이 아니어서 `PATH`가 최소화되어 있고 작업 디렉토리가 홈입니다. 스크립트가 상대 경로(`./db_backups`)를 쓰므로 `cd` 후 실행해야 백업 위치가 예측 가능합니다.
- `>`는 매일 로그를 덮어쓰므로 `>>`로 누적하고, `2>&1`로 에러까지 기록해야 실패 원인을 추적할 수 있습니다.
- `@daily`도 같은 의미입니다. 서버 타임존(UTC vs KST)에 따라 "자정"이 달라질 수 있음을 확인하세요.

## Level 4 - 동시 실행 차단 ([정답](./ex4_safe_file_ingestion.sh))
```bash
# 터미널 1
HOLD_SECONDS=10 bash exercises/solutions/ex4_safe_file_ingestion.sh
# 터미널 2 (10초 안에)
bash exercises/solutions/ex4_safe_file_ingestion.sh   # → 🚨 이미 다른 파이프라인 프로세스가 실행 중입니다
```
- 원본 스크립트는 실행이 너무 빨리 끝나서 두 터미널로 겹치게 실행하기 어렵습니다. 정답은 락을 잡은 채 기다리는 `HOLD_SECONDS`를 추가해 경쟁 상황을 재현합니다.
- `mkdir`은 "검사 후 생성"이 OS 수준에서 원자적이라 두 프로세스가 동시에 성공할 수 없습니다. `[ -f lock ] && touch lock` 방식은 검사와 생성 사이에 경쟁 조건이 생깁니다.
- 차단된 두 번째 프로세스는 `trap`을 등록하기 전에 종료하므로 첫 번째 프로세스의 락을 지우지 않습니다. trap 등록 순서가 중요한 이유입니다.
