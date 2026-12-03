"""
Month 2 종합 미션 - 프로덕션 배치 파이프라인 Airflow DAG

각 단계를 개별 태스크로 오케스트레이션합니다:
  stage_and_validate → load_dim_scd2 → load_fact_incremental
                     → quality_gate(실패 시 AirflowException) → volume_anomaly → audit_log

- 데이터 품질 게이트는 실제로 AirflowException 을 던져 태스크를 FAILED 처리합니다.
- DW 백엔드는 환경변수 MONTH2_PG_DSN 지정 시 실제 PostgreSQL, 아니면 sqlite 로 동작합니다.

검증(실제 실행):
  export MONTH2_PG_DSN="host=localhost port=5435 dbname=analytics_dw user=de_user password=de_password123"
  airflow dags test month2_enterprise_batch_pipeline 2026-08-30
  airflow dags list-runs -d month2_enterprise_batch_pipeline
"""
import os
import sys
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.empty import EmptyOperator
from airflow.operators.python import PythonOperator

# scripts 패키지를 import 경로에 추가
SCRIPTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from pipeline_engine import Month2BatchPipeline  # noqa: E402

STAGING_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "staging_area"
)


def _engine() -> Month2BatchPipeline:
    return Month2BatchPipeline(sqlite_path=os.environ.get("MONTH2_SQLITE", "production_dw.db"))


def t_stage_and_validate(**context):
    eng = _engine()
    conn = eng.connect()
    try:
        eng.init_schema(conn)
    finally:
        conn.close()
    valid = eng.stage_and_validate(context["ds"], staging_dir=STAGING_DIR)
    # 유효 레코드를 XCom 으로 다음 태스크에 전달
    return valid


def t_load_dim_scd2(**context):
    eng = _engine()
    conn = eng.connect()
    try:
        eng.load_dim_scd2(conn, context["ds"])
    finally:
        conn.close()


def t_load_fact(**context):
    eng = _engine()
    valid = context["ti"].xcom_pull(task_ids="stage_and_validate")
    conn = eng.connect()
    try:
        loaded = eng.load_fact_incremental(conn, context["ds"], valid)
    finally:
        conn.close()
    return loaded


def t_quality_gate(**context):
    eng = _engine()
    conn = eng.connect()
    try:
        eng.run_quality_gate(conn)  # 실패 시 AirflowException → 태스크 FAILED
    finally:
        conn.close()


def t_volume_anomaly(**context):
    eng = _engine()
    conn = eng.connect()
    try:
        eng.check_volume_anomaly(conn, context["ds"])
    finally:
        conn.close()


def t_audit_log(**context):
    eng = _engine()
    loaded = context["ti"].xcom_pull(task_ids="load_fact_incremental") or 0
    conn = eng.connect()
    try:
        run_id = eng.write_audit_log(conn, context["ds"], loaded, duration_ms=0)
    finally:
        conn.close()
    print(f"🏁 감사 로그 기록: {run_id}")


default_args = {
    "owner": "de_lead",
    "retries": 2,
    "retry_delay": timedelta(minutes=2),
    "execution_timeout": timedelta(minutes=30),
}

with DAG(
    dag_id="month2_enterprise_batch_pipeline",
    default_args=default_args,
    description="Month 2 종합 미션: 스테이징 검증 + SCD2 + Fact 증분 + 품질 게이트 + 감사",
    schedule="0 3 * * *",
    start_date=datetime(2026, 8, 1),
    catchup=False,
    max_active_runs=1,
    tags=["month2", "mission", "production"],
) as dag:

    start = EmptyOperator(task_id="start_pipeline")
    stage = PythonOperator(task_id="stage_and_validate", python_callable=t_stage_and_validate)
    dim = PythonOperator(task_id="load_dim_scd2", python_callable=t_load_dim_scd2)
    fact = PythonOperator(task_id="load_fact_incremental", python_callable=t_load_fact)
    quality = PythonOperator(task_id="quality_gate", python_callable=t_quality_gate)
    volume = PythonOperator(task_id="volume_anomaly", python_callable=t_volume_anomaly)
    audit = PythonOperator(task_id="audit_log", python_callable=t_audit_log)
    end = EmptyOperator(task_id="end_pipeline")

    start >> stage >> dim >> fact >> quality >> volume >> audit >> end
