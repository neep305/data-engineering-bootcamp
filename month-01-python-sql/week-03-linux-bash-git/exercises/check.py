#!/usr/bin/env python3
"""
Week 03 실습 과제 자동 채점기 (Exercise Checker)

사용법 (week-03-linux-bash-git 폴더 기준):
  python3 exercises/check.py ex1                    # 내 작업 파일/수정한 레슨 파일 채점
  python3 exercises/check.py ex3 --file my_cron.txt # 특정 파일 채점
  python3 exercises/check.py --all --solutions      # 정답 파일(solutions/)로 채점기 자체 검증 (CI 용)

모든 스크립트는 임시 디렉토리에서 실행되며, 레포지토리 안에 파일을 남기지 않습니다. bash 가 필요합니다.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

WEEK_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOL_DIR = os.path.join(WEEK_DIR, "exercises", "solutions")


class CheckFailed(AssertionError):
    pass


def expect(cond, msg):
    if not cond:
        raise CheckFailed(msg)


def bash(script, cwd, env=None, timeout=60, args=()):
    full_env = dict(os.environ, **(env or {}))
    return subprocess.run(["bash", script, *args], cwd=cwd, env=full_env, capture_output=True,
                          text=True, timeout=timeout)


# ------------------------------------------------------------------------------
# Exercise 1 - Level 1: 3회 이상 접속 IP → banned_ips.txt
# ------------------------------------------------------------------------------
SAMPLE_LOG = """\
192.168.1.10 - - [30/Aug/2026:10:00:01 +0900] "GET /api/v1/products HTTP/1.1" 200 1024
192.168.1.11 - - [30/Aug/2026:10:00:02 +0900] "POST /api/v1/orders HTTP/1.1" 201 512
192.168.1.10 - - [30/Aug/2026:10:00:05 +0900] "GET /api/v1/products HTTP/1.1" 200 1024
192.168.1.12 - - [30/Aug/2026:10:00:10 +0900] "GET /api/v1/users HTTP/1.1" 403 128
192.168.1.10 - - [30/Aug/2026:10:00:15 +0900] "GET /api/v1/products HTTP/1.1" 500 256
192.168.1.13 - - [30/Aug/2026:10:00:20 +0900] "GET /api/v1/health HTTP/1.1" 200 64
192.168.1.11 - - [30/Aug/2026:10:00:25 +0900] "POST /api/v1/orders HTTP/1.1" 201 512
192.168.1.10 - - [30/Aug/2026:10:00:30 +0900] "GET /api/v1/products HTTP/1.1" 200 1024
10.0.0.7 - - [30/Aug/2026:10:01:00 +0900] "GET /login HTTP/1.1" 401 64
10.0.0.7 - - [30/Aug/2026:10:01:01 +0900] "GET /login HTTP/1.1" 401 64
10.0.0.7 - - [30/Aug/2026:10:01:02 +0900] "GET /login HTTP/1.1" 401 64
192.168.1.11 - - [30/Aug/2026:10:01:05 +0900] "GET /api/v1/orders HTTP/1.1" 200 512
192.168.1.100 - - [30/Aug/2026:10:01:09 +0900] "GET / HTTP/1.1" 200 10
192.168.1.100 - - [30/Aug/2026:10:01:10 +0900] "GET / HTTP/1.1" 200 10
"""


def check_ex1(path):
    expect(os.path.exists(path), f"파일을 찾을 수 없습니다: {path}")
    counts = {}
    for line in SAMPLE_LOG.splitlines():
        ip = line.split()[0]
        counts[ip] = counts.get(ip, 0) + 1
    expected = {ip for ip, c in counts.items() if c >= 3}
    with tempfile.TemporaryDirectory() as work:
        with open(os.path.join(work, "access_sample.log"), "w") as f:
            f.write(SAMPLE_LOG)
        r = bash(path, work, args=["access_sample.log"])
        expect(r.returncode == 0, f"스크립트가 실패했습니다 (exit {r.returncode}).\n{r.stderr[-500:]}")
        out = os.path.join(work, "banned_ips.txt")
        expect(os.path.exists(out), "banned_ips.txt 파일이 생성되지 않았습니다.")
        lines = [l.split() for l in open(out).read().splitlines() if l.strip()]
        got = {parts[-1] for parts in lines}
        expect(got == expected and len(lines) == len(expected),
               f"3회 이상 접속 IP 목록이 다릅니다.\n  기대값: {sorted(expected)}\n  결과값: {sorted(got)}\n"
               "  힌트: 192.168.1.100 처럼 앞부분이 같은 IP 와 정확히 3회인 IP 경계 조건을 확인하세요.")
    return f"banned_ips.txt 에 IP {len(expected)}개 저장 확인 ({', '.join(sorted(expected))})"


# ------------------------------------------------------------------------------
# Exercise 2 - Level 2: 존재하지 않는 명령 호출 시 trap 정리 동작
# ------------------------------------------------------------------------------
def check_ex2(path):
    expect(os.path.exists(path), f"파일을 찾을 수 없습니다: {path}")
    with tempfile.TemporaryDirectory() as work:
        tmp_root = os.path.join(work, "tmp")
        os.mkdir(tmp_root)
        r = bash(path, work, env={"TMPDIR": tmp_root})
        out = r.stdout + r.stderr
        expect(r.returncode != 0, "존재하지 않는 명령어를 호출하면 set -e 로 스크립트가 실패(exit != 0)해야 합니다.")
        expect("command not found" in out or "not found" in out,
               "존재하지 않는 명령어 호출(command not found)이 출력에 없습니다.")
        expect(re.search(r"CLEANUP\].*에러", out),
               "trap cleanup 이 실행되어 '[CLEANUP] ... 에러' 메시지를 출력해야 합니다.")
        leftovers = os.listdir(tmp_root)
        expect(not leftovers, f"임시 디렉토리가 정리되지 않았습니다: {leftovers}")
    return f"exit {r.returncode} 로 중단 + trap cleanup 으로 임시 디렉토리 정리 확인"


# ------------------------------------------------------------------------------
# Exercise 3 - Level 3: 매일 자정 백업 Cron 식
# ------------------------------------------------------------------------------
def check_ex3(path):
    expect(os.path.exists(path), f"파일을 찾을 수 없습니다: {path}")
    entries = [l.strip() for l in open(path, encoding="utf-8").read().splitlines()
               if l.strip() and not l.strip().startswith("#") and "=" not in l.split()[0]]
    expect(len(entries) == 1, f"주석이 아닌 crontab 항목이 정확히 1줄이어야 합니다 (현재 {len(entries)}줄).")
    line = entries[0]
    m = re.match(r"^(@daily|@midnight)\s+(.*)$", line)
    if m:
        command = m.group(2)
    else:
        parts = line.split(None, 5)
        expect(len(parts) == 6, "crontab 형식은 '분 시 일 월 요일 명령어' 입니다.")
        minute, hour, dom, mon, dow, command = parts
        expect(minute == "0" and hour == "0", f"매일 00:00 이어야 하므로 분=0, 시=0 이어야 합니다 (현재 '{minute} {hour}').")
        expect(dom == "*" and mon == "*" and dow == "*", "매일 실행이므로 일/월/요일 필드는 '*' 여야 합니다.")
    expect("01_db_backup_pipeline.sh" in command, "명령어에 01_db_backup_pipeline.sh 실행이 포함되어야 합니다.")
    expect(re.search(r">>\s*/tmp/backup\.log", command),
           "로그는 덮어쓰지 않도록 '>> /tmp/backup.log' 로 누적 기록해야 합니다.")
    expect("2>&1" in command, "에러 로그도 남도록 표준에러를 '2>&1' 로 함께 리다이렉트하세요.")
    expect(re.search(r"(^|\s)(/|\$HOME|~)", command.split("01_db_backup_pipeline.sh")[0] + " ") or "cd " in command,
           "cron 은 홈 디렉토리에서 최소 환경으로 실행됩니다. 스크립트를 절대 경로로 지정하거나 cd 로 이동하세요.")
    return f"crontab 항목 확인: {line}"


# ------------------------------------------------------------------------------
# Exercise 4 - Level 4: 동시 실행 시 Lock 으로 두 번째 프로세스 차단
# ------------------------------------------------------------------------------
def check_ex4(path):
    expect(os.path.exists(path), f"파일을 찾을 수 없습니다: {path}")
    src = open(path, encoding="utf-8").read()
    supports_env = "${LOCK_DIR:-" in src and "HOLD_SECONDS" in src
    with tempfile.TemporaryDirectory() as work:
        if supports_env:
            lock = os.path.join(work, "pipeline_ingest.lock")
            env = {"LOCK_DIR": lock}
            first = subprocess.Popen(["bash", path], cwd=work, env=dict(os.environ, HOLD_SECONDS="3", **env),
                                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            deadline = time.time() + 10
            while not os.path.isdir(lock) and time.time() < deadline:
                time.sleep(0.05)
            expect(os.path.isdir(lock), "첫 번째 프로세스가 락 디렉토리를 만들지 않았습니다.")
            t0 = time.time()
            second = bash(path, work, env=env, timeout=30)
            elapsed = time.time() - t0
            first_out, _ = first.communicate(timeout=30)
            expect(first.returncode == 0, f"첫 번째 프로세스는 정상 종료해야 합니다 (exit {first.returncode}).\n{first_out[-400:]}")
            expect(not os.path.exists(lock), "첫 번째 프로세스 종료 후 락이 해제되어야 합니다.")
        else:
            m = re.search(r'LOCK_DIR="([^"$]+)"', src)
            expect(m, "LOCK_DIR 경로를 찾을 수 없습니다.")
            lock = m.group(1)
            expect(not os.path.exists(lock), f"락 {lock} 이 이미 존재합니다. 실행 중인 파이프라인이 없는지 확인하세요.")
            os.mkdir(lock)  # 다른 프로세스가 실행 중인 상황을 재현
            try:
                t0 = time.time()
                second = bash(path, work, timeout=30)
                elapsed = time.time() - t0
                expect(os.path.isdir(lock), "두 번째 프로세스가 다른 프로세스의 락을 지우면 안 됩니다.")
            finally:
                shutil.rmtree(lock, ignore_errors=True)
        out = second.stdout + second.stderr
        expect(second.returncode != 0, "두 번째 프로세스는 실패 코드(exit != 0)로 종료해야 합니다.")
        expect("이미 다른 파이프라인 프로세스가 실행 중" in out,
               "'이미 다른 파이프라인 프로세스가 실행 중입니다' 메시지가 출력되어야 합니다.")
        expect(elapsed < 2, f"두 번째 프로세스는 대기 없이 즉시 중단해야 합니다 ({elapsed:.1f}초 소요).")
        expect(not os.path.exists(os.path.join(work, "current_active_dataset.csv")) or supports_env,
               "차단된 프로세스가 데이터 파일을 건드리면 안 됩니다.")
    mode = "실제 동시 실행" if supports_env else "락 선점 시뮬레이션"
    return f"{mode}: 두 번째 프로세스 즉시 차단 (exit {second.returncode}, {elapsed:.2f}초)"


EXERCISES = {
    "ex1": (check_ex1, "exercises/work/ex1_banned_ips.sh", "ex1_banned_ips.sh"),
    "ex2": (check_ex2, "level-02-bash-scripting/01_error_handling.sh", "ex2_error_handling.sh"),
    "ex3": (check_ex3, "exercises/work/ex3_crontab.txt", "ex3_crontab.txt"),
    "ex4": (check_ex4, "level-04-dataops-advanced/03_safe_file_ingestion.sh", "ex4_safe_file_ingestion.sh"),
}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Week 03 실습 과제 채점기")
    ap.add_argument("exercise", nargs="?", choices=sorted(EXERCISES))
    ap.add_argument("--file", help="채점할 파일 경로 (기본: 과제가 지정한 레슨/작업 파일)")
    ap.add_argument("--all", action="store_true", help="모든 과제 채점")
    ap.add_argument("--solutions", action="store_true", help="solutions/ 정답 파일로 채점")
    args = ap.parse_args(argv)
    if not args.exercise and not args.all:
        ap.error("과제 번호(ex1~ex4) 또는 --all 을 지정하세요.")
    expect(shutil.which("bash"), "bash 가 필요합니다.")

    failed = 0
    for name in (sorted(EXERCISES) if args.all else [args.exercise]):
        fn, default_path, solution = EXERCISES[name]
        path = (os.path.abspath(args.file) if args.file else
                os.path.join(SOL_DIR, solution) if args.solutions else
                os.path.join(WEEK_DIR, default_path))
        try:
            print(f"✅ [{name}] PASS - {fn(path)}")
        except CheckFailed as e:
            failed += 1
            print(f"❌ [{name}] FAIL ({os.path.relpath(path, WEEK_DIR)})\n   {e}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
