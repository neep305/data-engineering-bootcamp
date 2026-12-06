#!/usr/bin/env python3
"""
Week 04 실습 과제 자동 채점기 (Exercise Checker)

사용법 (week-04-docker-month1-mission 폴더 기준):
  python3 exercises/check.py ex1                   # 정적 검사 + (Docker 데몬이 있으면) 실제 실행 검사
  python3 exercises/check.py ex2 --static-only     # Docker 없이 Dockerfile/compose 정적 검사만
  python3 exercises/check.py --all --solutions     # 정답 파일(solutions/)로 채점기 자체 검증
  python3 exercises/check.py --all --solutions --require-docker   # Docker 실행 검사가 SKIP 되면 실패 처리 (CI 용)

Docker 실행 검사는 이미지 빌드와 컨테이너 실행을 수반하며 수 분이 걸릴 수 있습니다.
실행 후 이 채점기가 만든 컨테이너/볼륨/이미지는 정리합니다.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime

WEEK_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOL_DIR = os.path.join(WEEK_DIR, "exercises", "solutions")
MULTISTAGE_CTX = os.path.join(WEEK_DIR, "level-02-dockerfile-optimization", "01_multistage_build")


class CheckFailed(AssertionError):
    pass


class Skipped(Exception):
    pass


def expect(cond, msg):
    if not cond:
        raise CheckFailed(msg)


def docker_available():
    if not shutil.which("docker"):
        return False
    return subprocess.run(["docker", "info"], capture_output=True).returncode == 0


def sh(cmd, cwd=None, timeout=900, check=True, env=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout,
                       env=dict(os.environ, **(env or {})))
    if check and r.returncode != 0:
        raise CheckFailed(f"명령 실패 (exit {r.returncode}): {' '.join(cmd)}\n{(r.stdout + r.stderr)[-1500:]}")
    return r


def load_yaml(path):
    try:
        import yaml
    except ImportError:
        raise Skipped("PyYAML 이 없어 compose 정적 검사를 건너뜁니다 (pip install pyyaml)")
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def to_seconds(value):
    m = re.fullmatch(r"\s*(?:(\d+)m)?\s*(?:(\d+(?:\.\d+)?)s)?\s*", str(value))
    expect(m and (m.group(1) or m.group(2)), f"시간 형식을 해석할 수 없습니다: {value!r} (예: 10s, 1m30s)")
    return int(m.group(1) or 0) * 60 + float(m.group(2) or 0)


def parse_ts(s):
    # Docker 타임스탬프(나노초, Z/오프셋) → datetime
    s = s.strip().replace("Z", "+00:00")
    s = re.sub(r"(\.\d{6})\d+", r"\1", s)
    return datetime.fromisoformat(s)


# ------------------------------------------------------------------------------
# Exercise 1 - Level 1: ./logs ↔ /app/logs 바인드 마운트
# ------------------------------------------------------------------------------
def check_ex1(path, live):
    expect(os.path.exists(path), f"파일을 찾을 수 없습니다: {path}")
    src = open(path, encoding="utf-8").read()
    bind = re.search(r'(-v|--volume)\s+"?\$\(pwd\)/logs"?:/app/logs|--mount\s+[^\n]*type=bind[^\n]*/app/logs', src)
    expect(bind, '호스트의 ./logs 를 컨테이너 /app/logs 에 바인드 마운트해야 합니다. 예: -v "$(pwd)/logs:/app/logs"')
    expect("docker run" in src, "docker run 명령이 없습니다.")
    if not live:
        return "정적 검사 통과 (바인드 마운트 옵션 확인)"
    with tempfile.TemporaryDirectory() as work:
        r = sh(["bash", path], cwd=work, timeout=300)
        logs = os.path.join(work, "logs")
        files = [f for f in os.listdir(logs)] if os.path.isdir(logs) else []
        expect(files, "컨테이너 실행 후 호스트 ./logs 디렉토리에 로그 파일이 없습니다.")
        content = "".join(open(os.path.join(logs, f), errors="ignore").read() for f in files)
        expect(content.strip(), "호스트에 생성된 로그 파일이 비어 있습니다.")
        sh(["docker", "run", "--rm", "-v", f"{work}:/w", "alpine:latest", "rm", "-rf", "/w/logs"], check=False)
    return f"실행 검사 통과: 호스트 ./logs 에 {len(files)}개 로그 파일 생성 확인"


# ------------------------------------------------------------------------------
# Exercise 2 - Level 2: Multi-stage 설치 경로 변경 & 이미지 용량 비교
# ------------------------------------------------------------------------------
def check_ex2(path, live):
    dockerfile = os.path.join(path, "Dockerfile") if os.path.isdir(path) else path
    expect(os.path.exists(dockerfile), f"Dockerfile 을 찾을 수 없습니다: {dockerfile}")
    src = open(dockerfile, encoding="utf-8").read()
    stages = re.findall(r"^FROM\s+\S+(?:\s+AS\s+(\w+))?", src, flags=re.I | re.M)
    expect(len(stages) >= 2, "Multi-stage 빌드는 FROM 이 2개 이상이어야 합니다.")
    builder = stages[0] or "0"
    m = re.search(r"pip install[^\n]*(?:--prefix[= ](\S+)|--target[= ](\S+))", src)
    expect(m, "Stage 1 의 pip 설치 경로를 --prefix=<경로> 또는 --target=<경로> 로 변경하세요 (기존: --user → /root/.local).")
    install_dir = (m.group(1) or m.group(2)).rstrip("/")
    expect(install_dir != "/root/.local", "설치 경로가 기존(/root/.local)과 같습니다.")
    expect(re.search(rf"COPY\s+--from={builder}\s+{re.escape(install_dir)}/?\s", src, flags=re.I),
           f"최종 단계에서 COPY --from={builder} {install_dir} ... 로 설치 결과만 복사해야 합니다.")
    final_stage = re.split(r"^FROM\s", src, flags=re.I | re.M)[-1]
    expect("build-essential" not in final_stage,
           "최종(런타임) 단계에 build-essential 같은 컴파일 도구가 남아 있으면 안 됩니다.")
    if not live:
        return f"정적 검사 통과 (설치 경로 {install_dir} → 런타임 단계로 복사)"

    single = os.path.join(SOL_DIR, "ex2_multistage", "Dockerfile.single")
    tags = {"multi": "de-ex2-multistage:check", "single": "de-ex2-singlestage:check"}
    try:
        sh(["docker", "build", "-q", "-f", dockerfile, "-t", tags["multi"], MULTISTAGE_CTX])
        sh(["docker", "build", "-q", "-f", single, "-t", tags["single"], MULTISTAGE_CTX])
        size = {k: int(sh(["docker", "image", "inspect", t, "--format", "{{.Size}}"]).stdout.strip())
                for k, t in tags.items()}
        run = sh(["docker", "run", "--rm", tags["multi"]], timeout=120)
    finally:
        sh(["docker", "rmi", "-f", *tags.values()], check=False)
    expect(size["multi"] < size["single"], f"Multi-stage 이미지({size['multi']:,}B)가 단일 단계({size['single']:,}B)보다 작아야 합니다.")
    saved = 100 * (1 - size["multi"] / size["single"])
    return (f"실행 검사 통과: 단일 {size['single']/1e6:.0f}MB → 멀티 {size['multi']/1e6:.0f}MB "
            f"({saved:.0f}% 절감), 런타임 컨테이너 실행 성공")


# ------------------------------------------------------------------------------
# Exercise 3 - Level 3: healthcheck 간격을 늘려도 ETL 이 DB 준비 후 시작되는지
# ------------------------------------------------------------------------------
def check_ex3(path, live):
    compose = os.path.join(path, "docker-compose.yml") if os.path.isdir(path) else path
    expect(os.path.exists(compose), f"docker-compose.yml 을 찾을 수 없습니다: {compose}")
    doc = load_yaml(compose)
    services = doc.get("services", {})
    db = next((n for n, s in services.items() if "healthcheck" in s), None)
    expect(db, "healthcheck 가 정의된 DB 서비스가 없습니다.")
    interval = to_seconds(services[db]["healthcheck"].get("interval", "30s"))
    expect(interval > 3, f"healthcheck interval 을 기존(3s)보다 늘려야 합니다 (현재 {interval:g}s).")
    etl = next((n for n, s in services.items() if db in (s.get("depends_on") or {})), None)
    expect(etl, f"{db} 에 depends_on 하는 ETL 서비스가 없습니다.")
    cond = services[etl]["depends_on"][db]
    expect(isinstance(cond, dict) and cond.get("condition") == "service_healthy",
           "ETL 서비스는 depends_on.condition: service_healthy 로 DB 준비 완료까지 대기해야 합니다.")
    if not live:
        return f"정적 검사 통과 (interval {interval:g}s, {etl} → {db} service_healthy)"

    project = "de-ex3-check"
    base = ["docker", "compose", "-p", project, "-f", compose]
    try:
        sh(base + ["up", "--build", "--abort-on-container-exit", "--exit-code-from", etl], timeout=600)
        ids = {n: sh(base + ["ps", "-a", "-q", n]).stdout.strip() for n in (db, etl)}
        db_state = json.loads(sh(["docker", "inspect", ids[db], "--format", "{{json .State}}"]).stdout)
        etl_state = json.loads(sh(["docker", "inspect", ids[etl], "--format", "{{json .State}}"]).stdout)
    finally:
        sh(base + ["down", "-v", "--rmi", "local"], check=False, timeout=300)
    healthy = [parse_ts(h["End"]) for h in db_state.get("Health", {}).get("Log", []) if h.get("ExitCode") == 0]
    expect(healthy, "DB healthcheck 성공 기록이 없습니다.")
    etl_start = parse_ts(etl_state["StartedAt"])
    db_start = parse_ts(db_state["StartedAt"])
    expect(etl_start >= min(healthy), "ETL 컨테이너가 DB healthy 판정 전에 시작되었습니다.")
    expect(etl_state.get("ExitCode") == 0, f"ETL 컨테이너가 실패했습니다 (exit {etl_state.get('ExitCode')}).")
    wait = (etl_start - db_start).total_seconds()
    return f"실행 검사 통과: DB 기동 후 {wait:.1f}초 대기 → 첫 healthy 판정 이후 ETL 시작 및 성공"


# ------------------------------------------------------------------------------
# Exercise 4 - Level 4: Month 1 E2E 파이프라인 실행 결과
# ------------------------------------------------------------------------------
def check_ex4(path, live):
    expect(os.path.exists(path), f"파일을 찾을 수 없습니다: {path}")
    if not live:
        raise Skipped("Month 1 E2E 미션은 Docker 데몬이 있어야 채점할 수 있습니다.")
    r = sh(["bash", path], timeout=900)
    out = r.stdout
    mart = re.search(r"mart_asset_daily_prices.*?\((\d+) rows?\)", out, flags=re.S)
    expect(mart and int(mart.group(1)) >= 1, "mart_asset_daily_prices 조회 결과가 없습니다.")
    audit = out.split("pipeline_execution_audit", 1)[-1]
    expect("SUCCESS" in audit, "pipeline_execution_audit 에 SUCCESS 상태 감사 로그가 없습니다.")
    return f"E2E 통과: mart_asset_daily_prices {mart.group(1)}행 적재, 감사 로그 SUCCESS 확인"


EXERCISES = {
    "ex1": (check_ex1, "exercises/work/ex1_bind_mount_logs.sh", "ex1_bind_mount_logs.sh"),
    "ex2": (check_ex2, "level-02-dockerfile-optimization/01_multistage_build/Dockerfile", "ex2_multistage/Dockerfile"),
    "ex3": (check_ex3, "level-03-compose-orchestration/02_etl_db_pipeline/docker-compose.yml",
            "ex3_etl_db_pipeline/docker-compose.yml"),
    "ex4": (check_ex4, "level-04-month1-production-pipeline/03_full_month1_pipeline/run_e2e_pipeline.sh",
            "../../level-04-month1-production-pipeline/03_full_month1_pipeline/run_e2e_pipeline.sh"),
}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Week 04 실습 과제 채점기")
    ap.add_argument("exercise", nargs="?", choices=sorted(EXERCISES))
    ap.add_argument("--file", help="채점할 파일 경로 (기본: 과제가 지정한 레슨/작업 파일)")
    ap.add_argument("--all", action="store_true", help="모든 과제 채점")
    ap.add_argument("--solutions", action="store_true", help="solutions/ 정답 파일로 채점")
    ap.add_argument("--static-only", action="store_true", help="Docker 실행 검사를 하지 않음")
    ap.add_argument("--require-docker", action="store_true", help="Docker 실행 검사를 건너뛰면 실패로 처리")
    args = ap.parse_args(argv)
    if not args.exercise and not args.all:
        ap.error("과제 번호(ex1~ex4) 또는 --all 을 지정하세요.")

    live = not args.static_only and docker_available()
    if not live and not args.static_only:
        print("ℹ️ Docker 데몬에 연결할 수 없어 정적 검사만 수행합니다.")
    failed = 0
    for name in (sorted(EXERCISES) if args.all else [args.exercise]):
        fn, default_path, solution = EXERCISES[name]
        path = (os.path.abspath(args.file) if args.file else
                os.path.normpath(os.path.join(SOL_DIR, solution)) if args.solutions else
                os.path.join(WEEK_DIR, default_path))
        try:
            print(f"✅ [{name}] PASS - {fn(path, live)}")
        except Skipped as e:
            print(f"⏭️ [{name}] SKIP - {e}")
            failed += 1 if args.require_docker else 0
        except CheckFailed as e:
            failed += 1
            print(f"❌ [{name}] FAIL ({os.path.relpath(path, WEEK_DIR)})\n   {e}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
