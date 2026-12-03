#!/usr/bin/env python3
"""
Week 06 - Level 2 - 실습 02: 전통적 PythonOperator + TaskInstance(ti) 기반 명시적 XCom

TaskFlow 자동 전달과 달리, ti.xcom_push(key, value) / ti.xcom_pull(task_ids, key) 로
여러 개의 명시적 키를 주고받는 클래식 패턴입니다.

검증:
  airflow tasks test explicit_xcom_demo producer 2026-08-30
  airflow dags test explicit_xcom_demo 2026-08-30
"""
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.python import PythonOperator

default_args = {"owner": "data_engineer", "retries": 1, "retry_delay": timedelta(minutes=1)}


def producer_task(**context):
    ti = context["ti"]
    processed_path = "s3://my-lakehouse-bucket/processed/2026-08-30/sales.parquet"
    row_count = 150000
    # 여러 개의 키를 명시적으로 push
    ti.xcom_push(key="processed_path", value=processed_path)
    ti.xcom_push(key="row_count", value=row_count)
    print(f"📤 [Push] processed_path={processed_path}, row_count={row_count}")


def consumer_task(**context):
    ti = context["ti"]
    target_path = ti.xcom_pull(task_ids="producer", key="processed_path")
    rows = ti.xcom_pull(task_ids="producer", key="row_count")
    print(f"📥 [Pull] target_path={target_path}, row_count={rows}")
    print(f"🚀 [Consumer] DW Bulk Copy 실행: {target_path} 경로에서 {rows:,}건 적재 시작")


with DAG(
    dag_id="explicit_xcom_demo",
    default_args=default_args,
    description="TaskInstance 기반 명시적 XCom push/pull",
    schedule="@daily",
    start_date=datetime(2026, 8, 1),
    catchup=False,
    tags=["level2", "xcom"],
) as dag:

    producer = PythonOperator(task_id="producer", python_callable=producer_task)
    consumer = PythonOperator(task_id="consumer", python_callable=consumer_task)

    producer >> consumer


if __name__ == "__main__":
    print(f"✅ DAG 생성 완료: {dag.dag_id}")
