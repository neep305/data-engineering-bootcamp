from datetime import datetime, timedelta

try:
    from airflow import DAG
    from airflow.operators.python import PythonOperator
    from airflow.operators.empty import EmptyOperator
except ImportError:
    class DAG:
        def __init__(self, *args, **kwargs): pass
        def __enter__(self): return self
        def __exit__(self, *args): pass
    class EmptyOperator:
        def __init__(self, *args, **kwargs): pass
        def __rshift__(self, other): return other
    class PythonOperator:
        def __init__(self, *args, **kwargs): pass
        def __rshift__(self, other): return other

def execute_batch_task(**context):
    from scripts.pipeline_engine import Month2BatchPipeline
    logical_date = context.get("ds", datetime.now().strftime("%Y-%m-%d"))
    engine = Month2BatchPipeline()
    engine.run_e2e_batch(batch_date=logical_date)

with DAG(
    dag_id="month2_enterprise_batch_pipeline",
    default_args={
        "owner": "de_lead",
        "retries": 2,
        "retry_delay": timedelta(minutes=2)
    },
    description="Month 2 종합 미션: SCD2 + Fact Sales + Data Quality DAG",
    schedule="0 3 * * *",
    start_date=datetime(2026, 8, 1),
    catchup=False,
    tags=["month2", "mission", "production"]
) as dag:

    start = EmptyOperator(task_id="start_pipeline")
    run_etl = PythonOperator(task_id="run_month2_etl_job", python_callable=execute_batch_task)
    end = EmptyOperator(task_id="end_pipeline")

    start >> run_etl >> end
