"""
Month 2 레슨 러너 자동 검증 (Weeks 05-08)

- Week 05/08 SQL·Python 러너: 레슨 폴더 복사본에서 실행
- Week 06-08 Airflow: 주차 폴더 DagBag import 오류 0건 + 주요 DAG 를 dag.test() 로 실제 실행
"""
import contextlib
import io
import os
import sqlite3
import subprocess
import sys

import pytest

from conftest import MONTH2, assert_ok, run

W05 = MONTH2 / "week-05-dimensional-modeling-scd"
W06 = MONTH2 / "week-06-airflow-core"
W07 = MONTH2 / "week-07-airflow-advanced"
W08 = MONTH2 / "week-08-batch-pipeline-mission"


# ------------------------------------------------------------------ Week 05: SQL (SQLite)
@pytest.mark.parametrize("level", sorted(p.name for p in W05.glob("level-0*")))
def test_week05_sql_runner(level, lesson_copy):
    lesson = lesson_copy(W05 / level)
    r = run([sys.executable, "run.py"], cwd=lesson)
    assert_ok(r)
    assert "완료" in r.output or "검증" in r.output


# ------------------------------------------------------------------ Week 08: Level 1-3 (Python + SQLite)
@pytest.mark.parametrize("level", ["level-01-staging-validation", "level-02-incremental-mart",
                                   "level-03-quality-monitoring"])
def test_week08_python_runner(level, lesson_copy):
    week = lesson_copy(W08)
    r = run([sys.executable, f"{level}/run.py"], cwd=week)
    assert_ok(r, "완료")


# ------------------------------------------------------------------ Airflow (Weeks 06-08)
EXPECTED_DAGS = {
    W06: {"catchup_backfill_demo", "connections_and_variables", "cron_schedule_demo", "explicit_xcom_demo",
          "large_payload_xcom_demo", "level01_first_bash_python_dag", "level01_task_dependencies",
          "logical_date_context", "production_safety_demo", "sales_daily_pipeline", "taskflow_api_demo"},
    W07: {"branch_source_selection", "deferrable_sensor_demo", "docker_isolated_ml_dag",
          "downstream_marketing_rollup", "dynamic_task_mapping_demo", "file_arrival_sensor",
          "ingest_clickstream_realtime", "ingest_customers_daily", "ingest_orders_hourly", "k8s_pod_spark_dag",
          "shortcircuit_gate", "trigger_rule_demo", "upstream_raw_event_ingestion"},
    W08: {"month2_enterprise_batch_pipeline"},
}

# (dag_id, DagRun 기대 상태, {task_id: 기대 상태}) — 센서/Docker/K8s DAG 는 외부 자원이 필요해 파싱만 검증
DAG_RUNS = [
    (W06, "catchup_backfill_demo", "success", {}),
    (W06, "connections_and_variables", "success", {}),
    (W06, "cron_schedule_demo", "success", {}),
    (W06, "explicit_xcom_demo", "success", {}),
    (W06, "large_payload_xcom_demo", "success", {}),
    (W06, "level01_first_bash_python_dag", "success", {}),
    (W06, "level01_task_dependencies", "success", {}),
    (W06, "logical_date_context", "success", {}),
    (W06, "sales_daily_pipeline", "success", {}),
    (W06, "taskflow_api_demo", "success", {}),
    (W07, "branch_source_selection", "success", {"aggregate_results": "success"}),
    (W07, "dynamic_task_mapping_demo", "success", {"summarize": "success"}),
    (W07, "ingest_customers_daily", "success", {}),
    (W07, "shortcircuit_gate", "success", {"process_data": "skipped"}),
    (W07, "trigger_rule_demo", "success", {"task_b_fails": "failed", "cleanup_all_done": "success"}),
    (W07, "upstream_raw_event_ingestion", "success", {}),
]


def _dagbag(folder):
    from airflow.models import DagBag
    with contextlib.redirect_stdout(io.StringIO()):
        return DagBag(dag_folder=str(folder), include_examples=False)


@pytest.mark.airflow
@pytest.mark.parametrize("week", list(EXPECTED_DAGS), ids=lambda p: p.name)
def test_airflow_dagbag_has_no_import_errors(week, airflow_home):
    bag = _dagbag(week)
    assert not bag.import_errors, "\n".join(f"{k}: {v[-800:]}" for k, v in bag.import_errors.items())
    assert set(bag.dags) == EXPECTED_DAGS[week], f"DAG 목록이 다릅니다: {sorted(bag.dags)}"


@pytest.mark.airflow
@pytest.mark.parametrize("week,dag_id,expected_state,expected_tasks", DAG_RUNS,
                         ids=[f"{w.name.split('-')[1]}-{d}" for w, d, _, _ in DAG_RUNS])
def test_airflow_dag_test_run(week, dag_id, expected_state, expected_tasks, airflow_home):
    from airflow.utils import timezone
    dag = _dagbag(week).dags[dag_id]
    for task in dag.tasks:  # 의도된 실패 태스크가 retry_delay 동안 대기하지 않도록
        task.retries = 0
    with contextlib.redirect_stdout(io.StringIO()):
        dr = dag.test(execution_date=timezone.datetime(2026, 8, 30))
    states = {ti.task_id: ti.state for ti in dr.get_task_instances()}
    assert dr.state == expected_state, states
    for task_id, state in expected_tasks.items():
        assert states.get(task_id) == state, states


@pytest.mark.airflow
def test_week06_failure_callback_builds_slack_payload(airflow_home):
    from datetime import timedelta
    from airflow.utils import timezone
    dag = _dagbag(W06).dags["production_safety_demo"]
    cb = dag.default_args["on_failure_callback"]

    class TI:
        dag_id, task_id, try_number, log_url = dag.dag_id, "always_fails", 1, "http://localhost"
        start_date, end_date, duration = timezone.utcnow() - timedelta(seconds=5), None, None

    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        cb({"task_instance": TI(), "ti": TI(), "ds": "2026-08-30", "exception": "boom"})
    assert "#de-alerts" in out.getvalue() and "always_fails" in out.getvalue()


@pytest.mark.airflow
def test_week08_production_dag_e2e_sqlite(airflow_home, tmp_path, monkeypatch):
    """Week 08 Level 4: 실제 DAG 를 SQLite DW 로 end-to-end 실행하고 감사 로그를 검증."""
    from airflow.utils import timezone
    dw = tmp_path / "production_dw.db"
    monkeypatch.setenv("MONTH2_SQLITE", str(dw))
    monkeypatch.delenv("MONTH2_PG_DSN", raising=False)
    dag = _dagbag(W08 / "level-04-production-e2e" / "dags").dags["month2_enterprise_batch_pipeline"]
    for task in dag.tasks:
        task.retries = 0
    with contextlib.redirect_stdout(io.StringIO()):
        dr = dag.test(execution_date=timezone.datetime(2026, 8, 30))
    states = {ti.task_id: ti.state for ti in dr.get_task_instances()}
    assert dr.state == "success", states
    conn = sqlite3.connect(dw)
    facts = conn.execute("SELECT COUNT(*) FROM fact_daily_sales").fetchone()[0]
    status, total = conn.execute(
        "SELECT status, total_records FROM pipeline_audit_log ORDER BY created_at DESC LIMIT 1").fetchone()
    assert facts > 0 and status == "SUCCESS" and total == facts


@pytest.mark.airflow
@pytest.mark.parametrize("runner", [
    W06 / "level-04-production-settings" / "03_standalone_airflow_runner.py",
    W07 / "level-04-container-operators" / "03_production_advanced_runner.py",
], ids=["week06", "week07"])
def test_airflow_week_integration_runner(runner, airflow_home):
    """레슨이 제공하는 통합 검증 러너(실제 airflow CLI 호출)가 끝까지 실행되는지."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("AIRFLOW")}
    r = subprocess.run([sys.executable, str(runner)], cwd=runner.parent, capture_output=True,
                       text=True, timeout=900, env=env)
    out = r.stdout + r.stderr
    assert r.returncode == 0, out[-3000:]
    assert "DAG 파싱 오류 0건" in out and "검증 완료" in out, out[-3000:]
