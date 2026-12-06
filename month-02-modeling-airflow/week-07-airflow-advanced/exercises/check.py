#!/usr/bin/env python3
"""
Week 07 실습 과제 자동 채점기 (Exercise Checker) - 실제 Apache Airflow 2.9.3 사용

사전 준비: Week 07 README 의 가상환경 + requirements.txt (Airflow + docker/cncf 프로바이더) 설치
사용법 (week-07-airflow-advanced 폴더 기준):
  python exercises/check.py ex1                   # 내가 수정한 레슨 DAG 파일 채점
  python exercises/check.py ex3 --file my.yaml     # 특정 파일 채점
  python exercises/check.py --all --solutions     # 정답 파일(solutions/)로 채점기 자체 검증 (CI 용)

채점기는 임시 AIRFLOW_HOME(sqlite 메타DB)을 만들어 사용하므로 기존 Airflow 환경을 건드리지 않습니다.
DAG 는 DagBag 으로 파싱하고, 필요한 경우 dag.test() 로 실제 1회 실행합니다.
"""
import argparse
import shutil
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
    _HOME = tempfile.mkdtemp(prefix="airflow_w7_check_")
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
        raise SystemExit("❌ apache-airflow 가 설치되어 있지 않습니다. Week 07 README 의 설치 절차를 따르세요.")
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
# Level 1: 분기 합류 태스크 trigger_rule = none_failed_min_one_success
# ------------------------------------------------------------------------------
def check_ex1(path):
    dag = load_dag(path, "branch_source_selection")
    agg = dag.get_task("aggregate_results")
    expect(str(agg.trigger_rule) == "none_failed_min_one_success",
           f"aggregate_results 의 trigger_rule 이 none_failed_min_one_success 여야 합니다 (현재 {agg.trigger_rule}).")
    state, states, _ = run_dag(dag)
    expect(state == "success", f"DAG 실행이 성공해야 합니다: {state} {states}")
    fetch = {k: v for k, v in states.items() if k.startswith("fetch_")}
    ran = [k for k, v in fetch.items() if v == "success"]
    skipped = [k for k, v in fetch.items() if v == "skipped"]
    expect(len(ran) == 1 and len(skipped) == len(fetch) - 1,
           f"분기 경로 1개만 실행되고 나머지는 SKIPPED 여야 합니다: {fetch}")
    expect(states.get("aggregate_results") == "success",
           f"스킵된 상위가 있어도 aggregate_results 는 실행(success)되어야 합니다: {states.get('aggregate_results')}")
    return f"선택 경로 {ran[0]} 실행, {len(skipped)}개 SKIPPED, aggregate_results success"


# ------------------------------------------------------------------------------
# Level 2: mode='reschedule' 원리 설명 (서술형 자가 점검)
# ------------------------------------------------------------------------------
KEYWORDS = [
    (r"poke", "poke 모드와의 비교"),
    (r"slot|슬롯", "워커 슬롯 점유/반납"),
    (r"reschedule|재스케줄|재예약", "reschedule 동작(up_for_reschedule)"),
    (r"poke_interval|간격|주기", "poke_interval 마다 재확인"),
    (r"starvation|고갈|기아|부족", "Worker Starvation(슬롯 고갈) 방지"),
    (r"deferr|트리거러|triggerer", "Deferrable Operator 와의 차이"),
]


def check_ex2(path):
    dag = load_dag(os.path.join(WEEK_DIR, "level-02-sensors-events", "01_file_s3_sensor.py"), "file_arrival_sensor")
    sensor = dag.get_task("wait_for_file")
    expect(sensor.mode == "reschedule", f"wait_for_file 센서의 mode 는 'reschedule' 이어야 합니다 (현재 {sensor.mode}).")
    expect(os.path.exists(path), f"답안 파일을 찾을 수 없습니다: {path}")
    body = re.sub(r"<!--.*?-->", "", open(path, encoding="utf-8").read(), flags=re.S)
    expect(len(re.sub(r"\s", "", body)) >= 200, "답안이 너무 짧습니다 (공백 제외 200자 이상 서술하세요).")
    missing = [label for pat, label in KEYWORDS if not re.search(pat, body, flags=re.I)]
    expect(not missing, "다음 관점이 답안에 빠져 있습니다: " + ", ".join(missing))
    return (f"센서 mode=reschedule (poke_interval={sensor.poke_interval}s, timeout={sensor.timeout}s) + "
            "서술형 답안 키워드 자가 점검 통과 (모범 답안과 비교해 보세요)")


# ------------------------------------------------------------------------------
# Level 3: YAML 에 ingest_inventory_hourly 추가 → DAG 4개 등록
# ------------------------------------------------------------------------------
def check_ex3(path):
    expect(os.path.exists(path), f"파일을 찾을 수 없습니다: {path}")
    factory = os.path.join(WEEK_DIR, "level-03-dynamic-dags", "01_yaml_driven_dag_factory.py")
    with tempfile.TemporaryDirectory() as work:
        shutil.copy(factory, work)
        shutil.copy(path, os.path.join(work, "pipeline_configs.yaml"))
        from airflow.models import DagBag
        with contextlib.redirect_stdout(io.StringIO()):
            bag = DagBag(dag_folder=os.path.join(work, os.path.basename(factory)), include_examples=False)
        expect(not bag.import_errors, "DAG 파싱 오류:\n" + "\n".join(bag.import_errors.values())[-1500:])
        expect(len(bag.dags) == 4, f"YAML 팩토리가 DAG 4개를 등록해야 합니다 (현재 {len(bag.dags)}개: {sorted(bag.dags)}).")
        expect("ingest_inventory_hourly" in bag.dags, "ingest_inventory_hourly DAG 가 등록되지 않았습니다.")
        dag = bag.dags["ingest_inventory_hourly"]
        import pendulum
        iv = dag.timetable.infer_manual_data_interval(run_after=pendulum.datetime(2026, 8, 30, 13, tz="UTC"))
        expect((iv.end - iv.start).total_seconds() == 3600, "ingest_inventory_hourly 는 매시간(@hourly) 스케줄이어야 합니다.")
        expect(dag.task_ids == ["start", "extract", "transform", "load"] or
               set(dag.task_ids) == {"start", "extract", "transform", "load"},
               f"팩토리 표준 태스크 4개가 생성되어야 합니다: {dag.task_ids}")
        state, states, log = run_dag(dag)
        expect(state == "success", f"ingest_inventory_hourly 실행이 성공해야 합니다: {state} {states}")
    return f"DAG 4개 등록 ({', '.join(sorted(bag.dags))}), 신규 DAG dag.test() 성공"


# ------------------------------------------------------------------------------
# Level 4: KubernetesPodOperator 리소스 8Gi / 16Gi
# ------------------------------------------------------------------------------
def _mem_gi(v):
    m = re.fullmatch(r"(\d+(?:\.\d+)?)(Gi|Mi|G|M)", str(v))
    expect(m, f"메모리 단위를 해석할 수 없습니다: {v!r} (예: 8Gi)")
    n = float(m.group(1))
    return {"Gi": n, "Mi": n / 1024, "G": n * 1e9 / 2**30, "M": n * 1e6 / 2**30}[m.group(2)]


def check_ex4(path):
    dag = load_dag(path, "k8s_pod_spark_dag")
    op = dag.get_task("spark_submit_on_k8s")
    res = op.container_resources
    expect(res is not None, "container_resources 가 지정되지 않았습니다.")
    req, lim = res.requests or {}, res.limits or {}
    expect(req.get("memory") == "8Gi", f"memory requests 는 8Gi 여야 합니다 (현재 {req.get('memory')}).")
    expect(lim.get("memory") == "16Gi", f"memory limits 는 16Gi 여야 합니다 (현재 {lim.get('memory')}).")
    expect(_mem_gi(req["memory"]) <= _mem_gi(lim["memory"]), "requests 는 limits 보다 클 수 없습니다.")
    return f"requests={req}, limits={lim} (Pod 스펙 DagBag 검증, 실제 클러스터 실행은 하지 않음)"


EXERCISES = {
    "ex1": (check_ex1, "level-01-branching-triggers/01_branch_python_operator.py", "ex1_branch_python_operator.py"),
    "ex2": (check_ex2, "exercises/work/ex2_reschedule_answer.md", "ex2_reschedule_answer.md"),
    "ex3": (check_ex3, "level-03-dynamic-dags/pipeline_configs.yaml", "ex3_pipeline_configs.yaml"),
    "ex4": (check_ex4, "level-04-container-operators/02_k8s_pod_operator_spec.py", "ex4_k8s_pod_operator_spec.py"),
}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Week 07 실습 과제 채점기 (Airflow)")
    ap.add_argument("exercise", nargs="?", choices=sorted(EXERCISES))
    ap.add_argument("--file", help="채점할 파일 경로 (기본: 과제가 지정한 레슨 파일)")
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
