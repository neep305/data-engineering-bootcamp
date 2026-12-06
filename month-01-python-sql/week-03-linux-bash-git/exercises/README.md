# Week 03 실습 과제 채점기 & 정답

[Week 03 README](../README.md)의 **🛠️ 실습 과제** 4개를 자동으로 채점합니다.
모든 명령은 `week-03-linux-bash-git/` 폴더에서 실행합니다. `bash`와 Python 3.10+가 필요합니다(Windows는 WSL2).
채점 스크립트는 임시 디렉토리에서 실행되므로 레포지토리에 파일을 남기지 않습니다.

| 과제 | 채점 대상 (기본값) | 채점 명령 |
| --- | --- | --- |
| Level 1 - 3회 이상 접속 IP 차단 목록 | `exercises/work/ex1_banned_ips.sh` 작성 | `python3 exercises/check.py ex1` |
| Level 2 - 없는 명령어 호출 시 trap 검증 | `level-02-bash-scripting/01_error_handling.sh` 수정 | `python3 exercises/check.py ex2` |
| Level 3 - 자정 백업 Cron 식 | `exercises/work/ex3_crontab.txt` 작성 | `python3 exercises/check.py ex3` |
| Level 4 - 동시 실행 Lock 차단 | `level-04-dataops-advanced/03_safe_file_ingestion.sh` | `python3 exercises/check.py ex4` |

- 다른 파일을 채점하려면 `--file 경로`, 전체 채점은 `--all`을 사용합니다.
- 정답과 해설: [`solutions/`](./solutions), [`solutions/ANSWERS.md`](./solutions/ANSWERS.md)

## 채점 기준 요약

- **ex1**: 채점기가 샘플 로그 경로를 `$1`로 넘깁니다. 작업 디렉토리에 `banned_ips.txt`가 생기고, 한 줄에 IP 하나씩 정확히 3회 이상 접속한 IP만 있어야 합니다.
- **ex2**: 스크립트가 0이 아닌 코드로 끝나고, `command not found`와 `[CLEANUP] ... 에러` 메시지가 출력되며, `mktemp` 임시 디렉토리가 지워져야 합니다.
- **ex3**: 주석이 아닌 항목 1줄. `0 0 * * *`(또는 `@daily`), 백업 스크립트를 절대 경로나 `cd`로 실행, `>> /tmp/backup.log 2>&1`로 누적 기록.
- **ex4**: 스크립트가 `LOCK_DIR`/`HOLD_SECONDS` 환경변수를 지원하면 실제로 두 프로세스를 동시에 띄워 확인합니다. 지원하지 않으면 락 디렉토리를 미리 만들어 "다른 프로세스가 실행 중"인 상황을 재현합니다. 두 번째 프로세스는 2초 안에 실패 코드와 함께 `이미 다른 파이프라인 프로세스가 실행 중입니다`를 출력해야 합니다.
