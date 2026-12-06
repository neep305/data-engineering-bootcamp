# 📂 Week 03: 단계별로 정복하는 Linux, Bash Scripting & Git

> **💡 학습 가이드**  
> 데이터 엔지니어링 실무에서 Linux와 Bash는 **파이프라인 자동화, 로그 분석, DB 백업, CI/CD 배포**의 근간이 되는 필수 역량입니다.  
> 본 문서는 **Linux 기본 파이프라인(Level 1)**부터 **견고한 Bash 스크립팅(Level 2)**, **Cron & DB 백업 자동화(Level 3)**, **DataOps 대용량 병렬/원자적 처리(Level 4)**까지 난이도별 4단계로 구성되어 있습니다.  
> **모든 레벨에는 각각 3개씩, 총 12개의 실제 동작하는 독립 실행 스크립트 파일이 제공됩니다.**

---

## 🗺️ 학습 로드맵 & 실습 스크립트 구성

```
[Level 1: Linux 시스템 & 텍스트 데이터 다루기]
  ├─ 01_file_pipeline.sh     👉 cat, grep, awk, sort, uniq 웹로그 분석 파이프라인
  ├─ 02_permissions_users.sh 👉 chmod, stat 파일 보안 권한 및 소유권 검사
  └─ 03_process_monitor.sh   👉 백그라운드(&) 프로세스 추적 및 시그널(kill/SIGTERM) 제어

[Level 2: 견고한 프로덕션 Bash 스크립팅]
  ├─ 01_error_handling.sh    👉 set -euo pipefail, trap EXIT 자원 자동 정리(Cleanup)
  ├─ 02_arg_parsing.sh       👉 getopts 기반 CLI 인자(날짜, 환경, 건수) 파싱
  └─ 03_log_cleaner.sh       👉 find + gzip + rm 로그 보관 주기(Retention) 자동화

[Level 3: 자동화 파이프라인 & Git 워크플로우]
  ├─ 01_db_backup_pipeline.sh 👉 DB 덤프 스트리밍 압축 & SHA256 체크섬 무결성 검증
  ├─ 02_cron_healthcheck.sh   👉 Cron 기반 소스 헬스체크 및 슬랙 웹훅 알림 시뮬레이션
  └─ 03_git_release_workflow.sh 👉 Git 브랜치 상태 점검 & 시맨틱 버저닝 릴리즈 태깅

[Level 4: DataOps 고급 엔지니어링 기법 (도전 과제)]
  ├─ 01_parallel_data_processor.sh 👉 xargs -P 기반 대용량 파일 멀티프로세스 병렬 처리
  ├─ 02_pre_commit_hook.sh         👉 Git Pre-commit Hook (민감정보/API Key 누출 자동 차단)
  └─ 03_safe_file_ingestion.sh     👉 Lockfile(중복 실행 방지) & 원자적 파일 교체(Atomic Rename)
```

---

## 🟢 Level 1: Linux 시스템 & 텍스트 데이터 다루기

Linux 쉘 환경에서 파일 스트림을 조합하여 대용량 텍스트 로그를 빠르게 집계하고 프로세스를 제어합니다.

### 📚 핵심 개념
1. **표준 입출력과 파이프(`|`):** 앞 명령어의 표준 출력(`stdout`)을 다음 명령어의 표준 입력(`stdin`)으로 바로 전달하여 디스크 I/O 없이 메모리 상에서 스트리밍 처리합니다.
2. **텍스트 3총사:** `grep`(패턴 필터링), `awk`(컬럼 추출 및 연산), `sort | uniq -c`(정렬 및 빈도 집계).
3. **권한 체계 (Permission):** `chmod 600`(소유자 전용), `chmod 644`(공개 읽기 가능), `chmod 755`(실행 가능).

### 🛠️ 실습 스크립트 목록 (3개)
* 📄 [01_file_pipeline.sh](./level-01-linux-basics/01_file_pipeline.sh)
  * **설명:** 웹 액세스 로그에서 HTTP 상태 코드별 발생 횟수 및 상위 트래픽 IP를 추출하고 5xx 서버 에러를 필터링합니다.
  * **실행:** `bash ./level-01-linux-basics/01_file_pipeline.sh`
* 📄 [02_permissions_users.sh](./level-01-linux-basics/02_permissions_users.sh)
  * **설명:** DB 비밀번호 환경파일(`600`)과 데이터 파일(`644`)의 권한을 변경하고 `stat`으로 검증합니다.
  * **실행:** `bash ./level-01-linux-basics/02_permissions_users.sh`
* 📄 [03_process_monitor.sh](./level-01-linux-basics/03_process_monitor.sh)
  * **설명:** 백그라운드(`&`)로 작업을 실행하고 PID를 추적하며, 지연 프로세스를 안전하게 종료(`kill -15`)합니다.
  * **실행:** `bash ./level-01-linux-basics/03_process_monitor.sh`

---

## 🟡 Level 2: 견고한 프로덕션 Bash 스크립팅

실무에서 에러로 인해 멈추거나 데이터가 손상되지 않는 안전한 Bash 스크립트 작성 표준을 익힙니다.

### 📚 핵심 개념
1. **오류 방어 3대 옵션 (`set -euo pipefail`):**
   * `-e`: 명령어 하나라도 실패하면 즉시 스크립트 중단.
   * `-u`: 정의되지 않은 변수 참조 시 에러 발생.
   * `-o pipefail`: 파이프라인(`cmd1 | cmd2`) 중간에 에러가 발생해도 감지.
2. **자원 정리 `trap`:** 에러가 나거나 스크립트가 비정상 종료되어도 임시 디렉토리 및 잠금 파일을 무조건 삭제(`trap cleanup EXIT`).
3. **CLI 인자 파싱 (`getopts`):** 파이프라인 실행 시 일자, 환경, 처리 건수 옵션을 표준 방식으로 주입.

### 🛠️ 실습 스크립트 목록 (3개)
* 📄 [01_error_handling.sh](./level-02-bash-scripting/01_error_handling.sh)
  * **설명:** `trap` 핸들러를 등록하여 스크립트 성공/실패 여부와 관계없이 임시 작업 디렉토리를 안전하게 청소합니다.
  * **실행:** `bash ./level-02-bash-scripting/01_error_handling.sh`
* 📄 [02_arg_parsing.sh](./level-02-bash-scripting/02_arg_parsing.sh)
  * **설명:** `getopts`로 `-d [날짜] -e [환경] -l [건수]` 옵션을 파싱하고 잘못된 환경값 입력을 사전 검증합니다.
  * **실행:** `bash ./level-02-bash-scripting/02_arg_parsing.sh -d 2026-08-30 -e prod -l 500`
* 📄 [03_log_cleaner.sh](./level-02-bash-scripting/03_log_cleaner.sh)
  * **설명:** `find -mtime`을 활용해 2일 지난 로그는 `gzip` 압축하고, 7일 지난 파일은 영구 삭제하여 디스크를 확보합니다.
  * **실행:** `bash ./level-02-bash-scripting/03_log_cleaner.sh`

---

## 🟠 Level 3: 자동화 파이프라인 & Git 워크플로우

정기적인 데이터베이스 백업, 상태 모니터링, 버전 관리를 통해 데이터 파이프라인을 엔터프라이즈 환경에 배포합니다.

### 📚 핵심 개념
1. **스트리밍 백업 및 무결성(Checksum):** DB 덤프를 디스크에 풀 파일로 쓰지 않고 파이프로 `gzip` 압축하며, `sha256sum`으로 데이터 변조/손상을 감지.
2. **Linux Cron 스케줄러:** `분 시 일 월 요일 명령어` 규칙으로 정기 배치 실행.
3. **Git Release 전략:** 메인 브랜치 상태 점검 후 시맨틱 버저닝 태그(`v1.0.0`) 발급 및 릴리즈.

### 🛠️ 실습 스크립트 목록 (3개)
* 📄 [01_db_backup_pipeline.sh](./level-03-cron-automation-git/01_db_backup_pipeline.sh)
  * **설명:** SQLite/Postgres DB를 덤프 즉시 gzip 스트리밍 압축하고, SHA256 체크섬을 생성한 뒤 무결성(`gzip -t`)을 테스트합니다.
  * **실행:** `bash ./level-03-cron-automation-git/01_db_backup_pipeline.sh`
* 📄 [02_cron_healthcheck.sh](./level-03-cron-automation-git/02_cron_healthcheck.sh)
  * **설명:** 외부 데이터 API 소스의 HTTP 응답 코드를 점검하고 타임아웃/장애 발생 시 알림 JSON을 발송합니다.
  * **실행:** `bash ./level-03-cron-automation-git/02_cron_healthcheck.sh`
* 📄 [03_git_release_workflow.sh](./level-03-cron-automation-git/03_git_release_workflow.sh)
  * **설명:** Git 작업 트리의 미커밋 변경사항(Dirty State)을 검사하고 안전하게 릴리즈 태그(`git tag -a`)를 생성합니다.
  * **실행:** `bash ./level-03-cron-automation-git/03_git_release_workflow.sh`

---

## 🔴 Level 4: DataOps 고급 엔지니어링 기법 (도전 과제)

대규모 파이프라인의 동시성 제어, 병렬성 극대화, CI/CD 보안 자동화를 구축합니다.

### 📚 핵심 개념
1. **멀티프로세스 병렬 처리 (`xargs -P`):** 수십 개의 파티션 파일을 CPU 코어 개수에 맞추어 병렬로 압축/변환하여 처리 시간을 획기적으로 단축.
2. **Git Pre-commit Hook:** 커밋 직전 AWS Access Key, 비밀번호 등 민감정보(Secret)가 코드에 하드코딩되었는지 정규식으로 감지하여 자동 차단.
3. **원자적 파일 교체(Atomic File Replacement):** 서비스 운영 중 데이터 파일을 직접 덮어쓰지 않고, 임시 파일 작성 후 `mv`로 교체하여 다운타임 및 읽기 오류를 원천 차단.

### 🛠️ 실습 스크립트 목록 (3개)
* 📄 [01_parallel_data_processor.sh](./level-04-dataops-advanced/01_parallel_data_processor.sh)
  * **설명:** 8개의 파티션 CSV 파일을 `xargs -n 1 -P 4`를 활용해 4개 워커 프로세스로 병렬 압축 처리합니다.
  * **실행:** `bash ./level-04-dataops-advanced/01_parallel_data_processor.sh`
* 📄 [02_pre_commit_hook.sh](./level-04-dataops-advanced/02_pre_commit_hook.sh)
  * **설명:** Git Hook 검사를 시뮬레이션하여 소스 코드 내 AWS Key(`AKIA...`)나 비밀번호 패턴 발견 시 커밋을 차단합니다.
  * **실행:** `bash ./level-04-dataops-advanced/02_pre_commit_hook.sh`
* 📄 [03_safe_file_ingestion.sh](./level-04-dataops-advanced/03_safe_file_ingestion.sh)
  * **설명:** `mkdir` 원자적 락을 통해 파이프라인 중복 실행을 차단하고, 임시 파일 작성 후 `mv`로 원자적 교체를 수행합니다.
  * **실행:** `bash ./level-04-dataops-advanced/03_safe_file_ingestion.sh`

---

## 🛠️ 실습 과제

> ✅ **자동 채점 & 정답:** 과제를 풀고 [`exercises/check.py`](./exercises/README.md)로 채점하세요. 정답과 해설은 [`exercises/solutions/`](./exercises/solutions/ANSWERS.md)에 있습니다.

1. **[Level 1 과제]**  
   웹로그에서 IP별 접속 횟수를 구한 뒤, 접속 횟수가 3회 이상인 IP만 필터링하여 `banned_ips.txt`에 저장하는 파이프라인 1줄 명령어를 작성하세요.
2. **[Level 2 과제]**  
   [01_error_handling.sh](./level-02-bash-scripting/01_error_handling.sh)를 수정하여, 스크립트 도중 존재하지 않는 명령어를 호출했을 때 `trap`이 정상 작동하고 에러 메시지가 출력되는지 검증하세요.
3. **[Level 3 과제]**  
   매일 자정(00:00)에 [01_db_backup_pipeline.sh](./level-03-cron-automation-git/01_db_backup_pipeline.sh)를 실행하고 백업 로그를 `/tmp/backup.log`에 기록하는 Cron 식을 작성하세요.
4. **[Level 4 과제]**  
   [03_safe_file_ingestion.sh](./level-04-dataops-advanced/03_safe_file_ingestion.sh)를 2개의 터미널 창에서 동시에 실행하여, 두 번째 프로세스가 "이미 다른 파이프라인 프로세스가 실행 중입니다"라는 메시지와 함께 즉시 중단되는지 확인하세요.

---

## 🎯 기술 면접 & 실무 Q&A

* **Q: Bash 스크립트 맨 위에 `set -euo pipefail`을 선언해야 하는 이유는 무엇인가요?**
  * **A:** 기본 Bash는 중간 명령어가 실패해도 다음 줄을 계속 실행하며, 오타로 정의되지 않은 변수를 참조하면 빈 문자열로 처리하여 의도치 않은 대량 삭제(`rm -rf /${UNDEFINED_VAR}`) 같은 재앙이 발생할 수 있습니다. `set -euo pipefail`을 적용하면 명령어 실패 시 즉시 중단(-e), 미정의 변수 참조 시 에러 발생(-u), 파이프라인 중간 에러 전파(-o pipefail)가 보장되어 안전성이 확보됩니다.
* **Q: 데이터 엔지니어링에서 원자적 파일 교체(Atomic File Replacement)가 중요한 이유는?**
  * **A:** 수 기가바이트 크기의 데이터 파일을 서비스 중인 경로에 직접 덮어쓰면, 다른 프로세스가 파일을 읽는 도중 불완전한 상태(Half-written data)를 읽어 정합성이 깨집니다. 임시 파일에 완벽히 쓴 뒤 POSIX `mv` 명령어로 원자적으로 교체(Inode 포인터 교체)하면 다운타임 없이 안전한 갱신이 보장됩니다.
