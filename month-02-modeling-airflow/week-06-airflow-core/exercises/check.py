#!/usr/bin/env python3
"""
Week 06 실습 과제 자동 채점기 (Exercise Checker) - 실제 Apache Airflow 2.9.3 사용

사전 준비: Week 06 README 의 가상환경 + requirements.txt (Airflow constraints) 설치
사용법 (week-06-airflow-core 폴더 기준):
  python exercises/check.py ex1                   # 내가 수정한 레슨 DAG 파일 채점
  python exercises/check.py ex2 --file my_dag.py  # 특정 DAG 파일 채점
  python exercises/check.py --all --solutions     # 정답 파일(solutions/)로 채점기 자체 검증 (CI 용)

채점기는 임시 AIRFLOW_HOME(sqlite 메타DB)을 만들어 사용하므로 기존 Airflow 환경을 건드리지 않습니다.
DAG 는 DagBag 으로 파싱하고, 필요한 경우 dag.test() 로 실제 1회 실행합니다.
"""
import argparse
import contextlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import timedelta

WEEK_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOL_DIR = os.path.join(WEEK_DIR, "exercises", "solutions")
_HOME = None


class CheckFailed(AssertionError):
    pass


def expect(cond, msg):
    if not cond:
        raise CheckFailed(msg)


def setup_airflow():
    """임시 AIRFLOW_HOME 을 만들고 메타DB를 초기화합니다 (airflow import 전에 호출)."""
    global _HOME
    if _HOME:
        return
    _HOME = tempfile.mkdtemp(prefix="airflow_w6_check_")
    os.environ.update({
        "AIRFLOW_HOME": _HOME,
        "AIRFLOW__CORE__LOAD_EXAMPLES": "False",
        "AIRFLOW__CORE__DAGS_FOLDER": os.path.join(_HOME, "dags"),
        "AIRFLOW__LOGGING__BASE_LOG_FOLDER": os.path.join(_HOME, "logs"),
        "AIRFLOW__CORE__UNIT_TEST_MODE": "False",
    })
    try:
        import airflow  # noqa: F401
    except ImportError:
        raise SystemExit("❌ apache-airflow 가 설치되어 있지 않습니다. Week 06 README 의 설치 절차를 따르세요.")
    r = subprocess.run([sys.executable, "-m", "airflow", "db", "migrate"], capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit("❌ airflow db migrate 실패:\n" + r.stderr[-1500:])


def load_dag(path, dag_id=None):
    expect(os.path.exists(path), f"파일을 찾을 수 없습니다: {path}")
    from airflow.models import DagBag
    with contextlib.redirect_stdout(io.StringIO()):
        bag = DagBag(dag_folder=path, include_examples=False, safe_mode=False)
    expect(not bag.import_errors, "DAG 파싱(import) 오류:\n" + "\n".join(bag.import_errors.values())[-1500:])
    expect(bag.dags, "파일에서 DAG 를 찾지 못했습니다.")
    if dag_id:
        expect(dag_id in bag.dags, f"dag_id '{dag_id}' 가 없습니다. (발견: {list(bag.dags)})")
        return bag.dags[dag_id]
    return next(iter(bag.dags.values()))


def run_dag(dag):
    """dag.test() 로 DagRun 1회 실행 후 (state, {task_id: state}, 로그) 반환"""
    from airflow.utils import timezone
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        dr = dag.test(execution_date=timezone.datetime(2026, 8, 30))
    states = {ti.task_id: ti.state for ti in dr.get_task_instances()}
    return dr.state, states, buf.getvalue()


# ------------------------------------------------------------------------------
# Level 1: retries=3, retry_delay=2분
# ------------------------------------------------------------------------------
def check_ex1(path):
    dag = load_dag(path, "level01_first_bash_python_dag")
    args = dag.default_args
    expect(args.get("retries") == 3, f"default_args 의 retries 는 3 이어야 합니다 (현재 {args.get('retries')}).")
    expect(args.get("retry_delay") == timedelta(minutes=2),
           f"retry_delay 는 timedelta(minutes=2) 여야 합니다 (현재 {args.get('retry_delay')}).")
    for t in dag.tasks:
        expect(t.retries == 3 and t.retry_delay == timedelta(minutes=2),
               f"태스크 {t.task_id} 에 재시도 설정이 적용되지 않았습니다 (retries={t.retries}, delay={t.retry_delay}).")
    state, states, _ = run_dag(dag)
    expect(state == "success", f"DAG 실행이 성공해야 합니다: {state} {states}")
    return f"모든 태스크 {len(dag.tasks)}개 retries=3 / retry_delay=2분 적용 + dag.test() 성공"


# ------------------------------------------------------------------------------
# Level 2: @task validate_data 단계 추가
# ------------------------------------------------------------------------------
def check_ex2(path):
    dag = load_dag(path, "taskflow_api_demo")
    expect("validate_data" in dag.task_ids, "validate_data 태스크가 없습니다 (@task def validate_data()).")
    v = dag.get_task("validate_data")
    expect("extract_order_data" in v.upstream_task_ids, "validate_data 는 extract_order_data 다음에 실행되어야 합니다.")
    expect("transform_order_summary" in v.downstream_task_ids, "validate_data 는 transform_order_summary 이전에 실행되어야 합니다.")

    payload = {"orders": [
        {"id": 1, "amount": 50000},
        {"id": 2, "amount": -3000},        # 음수 금액
        {"id": None, "amount": 1000},      # id 누락
        {"id": 4},                         # amount 누락
        {"id": 5, "amount": "abc"},        # 숫자가 아님
        {"id": 6, "amount": 0},            # 0원
        {"id": 7, "amount": 35000},
    ]}
    with contextlib.redirect_stdout(io.StringIO()):
        out = v.python_callable(payload)
    expect(isinstance(out, dict) and isinstance(out.get("orders"), list),
           "validate_data 는 extract 와 같은 형태({'orders': [...]})를 반환해야 다음 태스크가 그대로 동작합니다.")
    ids = [o.get("id") for o in out["orders"]]
    expect(ids == [1, 7], f"정상 주문(id 1, 7)만 남겨야 합니다. 결과 id: {ids}\n"
                          "  불량 기준: id 누락, amount 누락/숫자 아님/0 이하")

    state, states, _ = run_dag(dag)
    expect(state == "success", f"DAG 실행이 성공해야 합니다: {state} {states}")
    return "extract → validate_data → transform 연결, 불량 5건 필터링, dag.test() 성공"


# ------------------------------------------------------------------------------
# Level 3: @hourly 배치의 data_interval 차이
# ------------------------------------------------------------------------------
def check_ex3(path):
    dag = load_dag(path, "logical_date_context")
    import pendulum
    logical = pendulum.datetime(2026, 8, 30, 13, tz="UTC")
    interval = dag.timetable.infer_manual_data_interval(run_after=logical)
    delta = timedelta(seconds=(interval.end - interval.start).total_seconds())
    expect(delta == timedelta(hours=1),
           f"schedule 을 '@hourly' 로 바꿔야 합니다. 현재 data interval 길이: {delta}")
    state, states, log = run_dag(dag)
    expect(state == "success", f"DAG 실행이 성공해야 합니다: {state} {states}")
    # 로그의 타임스탬프(예: T01:00:00)와 헷갈리지 않도록 앞에 숫자/콜론이 없는 값만 인정
    expect(re.search(r"(?<![\d:.])(3600(\.0+)?\s*(초|s\b|sec)|1:00:00(?![\d+.])|60\s*분|1(\.0+)?\s*시간)", log),
           "render_incremental_sql 이 data_interval_end - data_interval_start 차이(예: 3600초, 1:00:00)를 출력해야 합니다.")
    return "schedule=@hourly, data_interval 길이 1시간(3600초) 계산·출력 확인"


# ------------------------------------------------------------------------------
# Level 4: Slack 페이로드에 duration 필드
# ------------------------------------------------------------------------------
class FakeTI:
    dag_id, task_id, try_number, log_url = "production_safety_demo", "always_fails", 1, "http://localhost/log"

    def __init__(self, start, end=None, duration=None):
        self.start_date, self.end_date, self.duration = start, end, duration


def _payload_from(callback, context):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        ret = callback(context)
    if isinstance(ret, dict):
        return ret
    text = buf.getvalue()
    m = re.search(r"\{.*\}", text, flags=re.S)
    expect(m, "콜백이 Slack 페이로드(JSON)를 출력하거나 반환해야 합니다.")
    return json.loads(m.group(0))


def _find_duration(payload):
    for att in payload.get("attachments", []):
        for f in att.get("fields", []):
            if "duration" in str(f.get("title", "")).lower() or "소요" in str(f.get("title", "")):
                return f.get("value")
    for k, v in payload.items():
        if "duration" in k.lower():
            return v
    return None


def check_ex4(path):
    dag = load_dag(path, "production_safety_demo")
    cb = dag.default_args.get("on_failure_callback")
    expect(callable(cb), "default_args 에 on_failure_callback 이 있어야 합니다.")
    from airflow.utils import timezone
    now = timezone.utcnow()
    # 실패 콜백 시점에는 ti.duration 이 아직 계산되지 않은(None) 경우가 많습니다.
    ctx = {"task_instance": FakeTI(start=now - timedelta(seconds=90)), "ds": "2026-08-30",
           "exception": "DB Lock Timeout"}
    ctx["ti"] = ctx["task_instance"]
    val = _find_duration(_payload_from(cb, ctx))
    expect(val is not None, "Slack 페이로드에 duration(실행 소요 시간) 필드가 없습니다.")
    num = re.search(r"\d+(\.\d+)?", str(val))
    expect(num and 85 <= float(num.group(0)) <= 120,
           f"ti.duration 이 None 이어도 start_date 기준으로 소요 시간(약 90초)을 계산해야 합니다. 현재 값: {val!r}")
    return f"Slack 페이로드 duration 필드 확인 (start_date 기준 계산값: {val})"


EXERCISES = {
    "ex1": (check_ex1, "level-01-dag-basics/01_first_bash_python_dag.py", "ex1_first_bash_python_dag.py"),
    "ex2": (check_ex2, "level-02-taskflow-xcom/01_taskflow_etl_pipeline.py", "ex2_taskflow_validate_data.py"),
    "ex3": (check_ex3, "level-03-scheduling-backfill/01_logical_date_context.py", "ex3_logical_date_hourly.py"),
    "ex4": (check_ex4, "level-04-production-settings/02_sla_failure_callback.py", "ex4_sla_failure_callback.py"),
}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Week 06 실습 과제 채점기 (Airflow)")
    ap.add_argument("exercise", nargs="?", choices=sorted(EXERCISES))
    ap.add_argument("--file", help="채점할 DAG 파일 경로 (기본: 과제가 지정한 레슨 파일)")
    ap.add_argument("--all", action="store_true", help="모든 과제 채점")
    ap.add_argument("--solutions", action="store_true", help="solutions/ 정답 파일로 채점")
    args = ap.parse_args(argv)
    if not args.exercise and not args.all:
        ap.error("과제 번호(ex1~ex4) 또는 --all 을 지정하세요.")
    setup_airflow()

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
