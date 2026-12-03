#!/usr/bin/env python3
"""
Week 06 - Level 4 - 실습 01: Connection & Variable 로 비밀정보 하드코딩 방지

- Variable/Connection 조회는 반드시 **태스크 실행 시점(콜러블 내부)** 에서 수행해야 합니다.
  DAG 최상위(top-level)에서 조회하면 매 파싱마다 메타DB를 때려 스케줄러가 느려집니다.
- 값은 코드에 두지 않고 환경변수(AIRFLOW_VAR_*, AIRFLOW_CONN_*) 또는 메타스토어로 주입합니다.

검증:
  export AIRFLOW_VAR_BATCH_SIZE=20000
  export AIRFLOW_CONN_POSTGRES_DW='postgresql://de_etl_user:secret@dw.internal:5432/analytics'
  airflow tasks test connections_and_variables read_config 2026-08-30
"""
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.python import PythonOperator

default_args = {"owner": "data_engineer", "retries": 1, "retry_delay": timedelta(minutes=1)}


def read_config(**context):
    from airflow.hooks.base import BaseHook
    from airflow.models import Variable

    # AIRFLOW_VAR_BATCH_SIZE 환경변수 또는 메타스토어에서 조회, 없으면 기본값
    batch_size = Variable.get("BATCH_SIZE", default_var="5000")
    print(f"📌 Variable BATCH_SIZE = {batch_size}")

    try:
        conn = BaseHook.get_connection("postgres_dw")
        print(f"🔌 Connection postgres_dw = {conn.login}@{conn.host}:{conn.port}/{conn.schema}")
    except Exception as e:  # 연결이 등록되지 않은 로컬 환경 대비
        print(f"ℹ️ Connection 'postgres_dw' 미등록: {e}")
        print("   👉 등록: export AIRFLOW_CONN_POSTGRES_DW='postgresql://user:pw@host:5432/db'")


with DAG(
    dag_id="connections_and_variables",
    default_args=default_args,
    description="Connection/Variable 안전 조회 패턴",
    schedule="@daily",
    start_date=datetime(2026, 8, 1),
    catchup=False,
    tags=["level4", "production", "secrets"],
) as dag:

    PythonOperator(task_id="read_config", python_callable=read_config)


if __name__ == "__main__":
    print(f"✅ DAG 생성 완료: {dag.dag_id}")
