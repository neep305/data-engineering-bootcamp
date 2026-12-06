#!/usr/bin/env python3
"""
Week 08 실습 과제 자동 채점기 (Exercise Checker)

사용법 (week-08-batch-pipeline-mission 폴더 기준):
  python exercises/check.py ex1                    # 내가 수정한 레슨 파일 채점
  python exercises/check.py ex2 --file my.py       # 특정 파일 채점
  python exercises/check.py --all --solutions      # 정답 파일(solutions/)로 채점기 자체 검증 (CI 용)
  python exercises/check.py ex4 --postgres         # Level 4 를 Docker PostgreSQL + run_e2e_mission.sh 로 채점

ex1~ex3 은 표준 라이브러리만 사용합니다. ex4 는 Apache Airflow 2.9.3 이 필요하며 (README 설치 절차),
기본은 임시 AIRFLOW_HOME + SQLite DW 로 실제 DAG 를 dag.test() 실행합니다.
"""
import argparse
import contextlib
import importlib.util
import io
import json
import os
import re
import sqlite3
import subprocess
import sys
import tempfile

WEEK_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOL_DIR = os.path.join(WEEK_DIR, "exercises", "solutions")
L4_DIR = os.path.join(WEEK_DIR, "level-04-production-e2e")


class CheckFailed(AssertionError):
    pass


def expect(cond, msg):
    if not cond:
        raise CheckFailed(msg)


def load_module(path):
    expect(os.path.exists(path), f"파일을 찾을 수 없습니다: {path}")
    name = "exercise_target_" + re.sub(r"\W", "_", os.path.splitext(os.path.basename(path))[0])
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            spec.loader.exec_module(mod)
    except Exception as e:
        raise CheckFailed(f"모듈 import 실패: {type(e).__name__}: {e}")
    return mod


def quiet(fn, *a, **kw):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*a, **kw)


# ------------------------------------------------------------------------------
# Level 1: timestamp 날짜 포맷(YYYY-MM-DDTHH:MM:SS) 검증
# ------------------------------------------------------------------------------
CASES = [
    ("EVT-1", "2026-08-30T10:15:00", True),
    ("EVT-2", "2026-08-30T23:59:59", True),
    ("EVT-3", "2026-08-30 10:15:00", False),     # T 구분자 없음
    ("EVT-4", "2026/08/30T10:15:00", False),     # 구분자 오류
    ("EVT-5", "2026-08-30T10:15", False),        # 초 누락
    ("EVT-6", "30-08-2026T10:15:00", False),     # 순서 오류
    ("EVT-7", "2026-08-30T10:15:00Z", False),    # 허용 포맷 외 접미사
    ("EVT-8", None, False),                      # 필드 누락
]


def check_ex1(path):
    mod = load_module(path)
    fn = getattr(mod, "validate_and_clean_staging_data", None)
    expect(fn, "validate_and_clean_staging_data 함수가 없습니다.")
    with tempfile.TemporaryDirectory() as work:
        src = os.path.join(work, "events.jsonl")
        with open(src, "w", encoding="utf-8") as f:
            for eid, ts, _ in CASES:
                row = {"event_id": eid, "user_id": "U-1", "event_type": "PURCHASE", "amount": 1000}
                if ts is not None:
                    row["timestamp"] = ts
                f.write(json.dumps(row) + "\n")
        valid = quiet(fn, src)
    got = sorted(r["event_id"] for r in valid)
    want = sorted(e for e, _, ok in CASES if ok)
    wrong_pass = sorted(set(got) - set(want))
    wrong_drop = sorted(set(want) - set(got))
    expect(not wrong_pass and not wrong_drop,
           f"timestamp 포맷 검증 결과가 다릅니다.\n  잘못 통과: {[(e, t) for e, t, _ in CASES if e in wrong_pass]}\n"
           f"  잘못 격리: {wrong_drop}\n  힌트: re.fullmatch(r'\\d{{4}}-\\d{{2}}-\\d{{2}}T\\d{{2}}:\\d{{2}}:\\d{{2}}', ts)")
    # 보너스: 존재하지 않는 날짜(2026-02-30)까지 거르는지
    with tempfile.TemporaryDirectory() as work:
        src = os.path.join(work, "bonus.jsonl")
        with open(src, "w") as f:
            f.write(json.dumps({"event_id": "B-1", "user_id": "U", "amount": 1, "timestamp": "2026-02-30T10:00:00"}) + "\n")
        bonus = not quiet(fn, src)
    return (f"포맷 8개 케이스 판정 일치 (정상 {len(want)}건 통과, 불량 {len(CASES) - len(want)}건 격리)"
            + (" + 보너스: 달력에 없는 날짜도 격리" if bonus else " (보너스: 2026-02-30 같은 달력 오류는 아직 통과)"))


# ------------------------------------------------------------------------------
# Level 2: phone_number 변경 시 SCD2 새 버전
# ------------------------------------------------------------------------------
def check_ex2(path):
    mod = load_module(path)
    load = getattr(mod, "load_dim_customer_scd2", None)
    expect(load, "load_dim_customer_scd2 함수가 없습니다.")
    conn = sqlite3.connect(":memory:")
    quiet(load, conn, [{"customer_id": "C-1", "tier": "SILVER", "city": "Seoul", "phone_number": "010-1111-1111"},
                       {"customer_id": "C-2", "tier": "GOLD", "city": "Busan", "phone_number": "010-2222-2222"}], "2026-01-01")
    cols = [r[1] for r in conn.execute("PRAGMA table_info(dim_customer_mart)")]
    expect("phone_number" in cols, "dim_customer_mart 에 phone_number 컬럼이 없습니다.")
    # 전화번호만 변경
    quiet(load, conn, [{"customer_id": "C-1", "tier": "SILVER", "city": "Seoul", "phone_number": "010-9999-9999"}], "2026-08-30")
    rows = conn.execute("SELECT phone_number, effective_from, effective_to, is_current FROM dim_customer_mart "
                        "WHERE customer_id = 'C-1' ORDER BY customer_sk").fetchall()
    expect(len(rows) == 2, f"전화번호 변경 시 C-1 에 새 버전이 생겨야 합니다 (현재 {len(rows)}개 버전).")
    expect(rows[0][3] == 0 and rows[0][2] == "2026-08-30", f"이전 버전은 effective_to='2026-08-30', is_current=0 으로 마감되어야 합니다: {rows[0]}")
    expect(rows[1][0] == "010-9999-9999" and rows[1][3] == 1, f"새 버전은 바뀐 번호로 is_current=1 이어야 합니다: {rows[1]}")
    # 같은 데이터 재적재 → 새 버전 없음 (멱등)
    quiet(load, conn, [{"customer_id": "C-1", "tier": "SILVER", "city": "Seoul", "phone_number": "010-9999-9999"}], "2026-08-31")
    n = conn.execute("SELECT COUNT(*) FROM dim_customer_mart WHERE customer_id = 'C-1'").fetchone()[0]
    expect(n == 2, "변경이 없는 재적재에서는 새 버전이 생기면 안 됩니다 (멱등성).")
    # 기존 호출 방식(phone_number 없음)도 동작해야 함
    try:
        quiet(load, conn, [{"customer_id": "C-3", "tier": "SILVER", "city": "Incheon"}], "2026-08-31")
    except Exception as e:
        raise CheckFailed(f"phone_number 키가 없는 기존 입력도 처리해야 합니다 (하위 호환): {type(e).__name__}: {e}")
    # 기존 기능(tier 변경) 회귀
    quiet(load, conn, [{"customer_id": "C-2", "tier": "VIP", "city": "Busan", "phone_number": "010-2222-2222"}], "2026-09-01")
    n2 = conn.execute("SELECT COUNT(*) FROM dim_customer_mart WHERE customer_id = 'C-2'").fetchone()[0]
    expect(n2 == 2, "tier 변경 시 새 버전을 만드는 기존 기능이 유지되어야 합니다.")
    return "전화번호 변경 → 새 버전 발급, 무변경 재적재 멱등, 하위 호환, tier 변경 회귀 확인"


# ------------------------------------------------------------------------------
# Level 3: 참조 무결성 (fact_daily_sales.user_sk ∈ dim_user_scd2.user_sk)
# ------------------------------------------------------------------------------
def _ri_db(fact_sks):
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE dim_user_scd2 (user_sk INTEGER PRIMARY KEY, user_id TEXT, is_current INT)")
    conn.executemany("INSERT INTO dim_user_scd2 VALUES (?,?,1)", [(1, "U-1"), (2, "U-2"), (3, "U-3")])
    conn.execute("CREATE TABLE fact_daily_sales (order_id TEXT, user_sk INT, amount INT)")
    conn.executemany("INSERT INTO fact_daily_sales VALUES (?,?,1000)", [(f"O-{i}", sk) for i, sk in enumerate(fact_sks)])
    conn.commit()
    return conn


def check_ex3(path):
    mod = load_module(path)
    fn = getattr(mod, "check_referential_integrity", None)
    expect(fn, "check_referential_integrity(conn, fact_table='fact_daily_sales', dim_table='dim_user_scd2', "
               "key='user_sk') 함수를 추가하세요.")
    try:
        quiet(fn, _ri_db([1, 2, 2, 3]))
    except AssertionError as e:
        raise CheckFailed(f"모든 user_sk 가 차원에 존재하는데 실패했습니다: {e}")
    for sks, label in (([1, 2, 99], "존재하지 않는 user_sk=99"), ([1, None], "NULL user_sk")):
        try:
            quiet(fn, _ri_db(sks))
        except AssertionError as e:
            expect(re.search(r"\d", str(e)), "실패 메시지에 고아 레코드 건수를 포함하세요.")
            continue
        raise CheckFailed(f"{label} 고아 팩트가 있으면 AssertionError 를 발생시켜야 합니다.")
    return "고아 팩트(미존재 키·NULL 키) 감지 시 AssertionError, 정상 데이터 통과 확인"


# ------------------------------------------------------------------------------
# Level 4: 종합 미션 E2E 실행 + 감사 로그
# ------------------------------------------------------------------------------
def check_ex4(path, postgres=False):
    if postgres:
        r = subprocess.run(["bash", os.path.join(L4_DIR, "run_e2e_mission.sh")], capture_output=True, text=True, timeout=900)
        out = r.stdout + r.stderr
        expect(r.returncode == 0, f"run_e2e_mission.sh 실패 (exit {r.returncode}):\n{out[-1500:]}")
        audit = out.split("pipeline_audit_log", 1)[-1]
        expect("SUCCESS" in audit, "pipeline_audit_log 조회 결과에 SUCCESS 가 없습니다.")
        return "Docker PostgreSQL DW 대상 run_e2e_mission.sh 성공 + 감사 로그 SUCCESS (정리: docker compose -p airflow_month2 down)"

    home = tempfile.mkdtemp(prefix="airflow_w8_check_")
    dw = os.path.join(home, "production_dw.db")
    os.environ.update({
        "AIRFLOW_HOME": home, "AIRFLOW__CORE__LOAD_EXAMPLES": "False",
        "AIRFLOW__CORE__DAGS_FOLDER": os.path.join(L4_DIR, "dags"),
        "AIRFLOW__LOGGING__BASE_LOG_FOLDER": os.path.join(home, "logs"), "MONTH2_SQLITE": dw,
    })
    os.environ.pop("MONTH2_PG_DSN", None)
    try:
        import airflow  # noqa: F401
    except ImportError:
        raise CheckFailed("ex4 는 apache-airflow 가 필요합니다. README 의 설치 절차를 따르세요.")
    r = subprocess.run([sys.executable, "-m", "airflow", "db", "migrate"], capture_output=True, text=True)
    expect(r.returncode == 0, "airflow db migrate 실패:\n" + r.stderr[-1000:])
    from airflow.models import DagBag
    from airflow.utils import timezone
    with contextlib.redirect_stdout(io.StringIO()):
        bag = DagBag(dag_folder=path, include_examples=False)
    expect(not bag.import_errors, "DAG 파싱 오류:\n" + "\n".join(bag.import_errors.values())[-1500:])
    dag = bag.dags.get("month2_enterprise_batch_pipeline")
    expect(dag, "month2_enterprise_batch_pipeline DAG 가 없습니다.")
    with contextlib.redirect_stdout(io.StringIO()):
        dr = dag.test(execution_date=timezone.datetime(2026, 8, 30))
    states = {ti.task_id: ti.state for ti in dr.get_task_instances()}
    expect(dr.state == "success", f"DAG 실행 실패: {dr.state} {states}")
    conn = sqlite3.connect(dw)
    audit = conn.execute("SELECT run_id, batch_date, status, total_records FROM pipeline_audit_log").fetchall()
    facts = conn.execute("SELECT COUNT(*) FROM fact_daily_sales").fetchone()[0]
    expect(audit and audit[-1][2] == "SUCCESS", f"pipeline_audit_log 에 SUCCESS 기록이 없습니다: {audit}")
    expect(audit[-1][3] == facts > 0, f"감사 로그 total_records({audit[-1][3]}) 와 fact 적재 건수({facts}) 가 같아야 합니다.")
    return (f"태스크 {len(states)}개 모두 success, fact {facts}건 적재, 감사 로그 {audit[-1][0]} SUCCESS "
            "(SQLite DW 대체 실행: PostgreSQL 검증은 --postgres)")


EXERCISES = {
    "ex1": (check_ex1, "level-01-staging-validation/02_schema_validator.py", "ex1_schema_validator.py"),
    "ex2": (check_ex2, "level-02-incremental-mart/01_dim_customer_scd2_loader.py", "ex2_dim_customer_scd2_loader.py"),
    "ex3": (check_ex3, "level-03-quality-monitoring/01_null_and_range_checker.py", "ex3_null_and_range_checker.py"),
    "ex4": (check_ex4, "level-04-production-e2e/dags/month2_production_batch_dag.py",
            "../../level-04-production-e2e/dags/month2_production_batch_dag.py"),
}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Week 08 실습 과제 채점기")
    ap.add_argument("exercise", nargs="?", choices=sorted(EXERCISES))
    ap.add_argument("--file", help="채점할 파일 경로 (기본: 과제가 지정한 레슨 파일)")
    ap.add_argument("--all", action="store_true", help="모든 과제 채점")
    ap.add_argument("--solutions", action="store_true", help="solutions/ 정답 파일로 채점")
    ap.add_argument("--postgres", action="store_true", help="ex4 를 Docker PostgreSQL + run_e2e_mission.sh 로 채점")
    ap.add_argument("--skip-airflow", action="store_true", help="--all 에서 Airflow 가 필요한 ex4 를 건너뜀")
    args = ap.parse_args(argv)
    if not args.exercise and not args.all:
        ap.error("과제 번호(ex1~ex4) 또는 --all 을 지정하세요.")

    names = sorted(EXERCISES) if args.all else [args.exercise]
    if args.skip_airflow:
        names = [n for n in names if n != "ex4"]
    failed = 0
    for name in names:
        fn, default_path, solution = EXERCISES[name]
        path = (os.path.abspath(args.file) if args.file else
                os.path.normpath(os.path.join(SOL_DIR, solution)) if args.solutions else
                os.path.join(WEEK_DIR, default_path))
        try:
            msg = fn(path, postgres=args.postgres) if name == "ex4" else fn(path)
            print(f"✅ [{name}] PASS - {msg}")
        except CheckFailed as e:
            failed += 1
            print(f"❌ [{name}] FAIL ({os.path.relpath(path, WEEK_DIR)})\n   {e}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
