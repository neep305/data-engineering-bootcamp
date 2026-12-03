#!/usr/bin/env python3
"""
Week 06 - Level 1 - 실습 03: `airflow tasks test`로 단일 태스크만 격리 디버깅하기

`airflow tasks test`는 스케줄러/메타DB DagRun 없이 **단일 TaskInstance만 즉시 실행**하여
로컬에서 태스크 로직을 빠르게 디버깅하는 실무 표준 명령입니다. XCom은 실제로 push 되지만
DagRun 상태에는 커밋되지 않습니다.

실행 예시:
  export AIRFLOW_HOME=~/airflow_scratch && airflow db migrate
  airflow tasks test sales_daily_pipeline extract_sales 2026-08-30
  airflow tasks test sales_daily_pipeline transform_sales 2026-08-30
"""
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.python import PythonOperator

default_args = {
    "owner": "data_engineer",
    "retries": 1,
    "retry_delay": timedelta(minutes=1),
}


def extract_sales(**context):
    ds = context["ds"]
    print(f"📥 [extract_sales] logical_date={ds} 기준 원천 DB에서 5,000건 추출 성공")
    return 5000


def transform_sales(**context):
    # 선행 태스크가 push 한 XCom 값을 pull (tasks test 로도 실제 동작)
    row_count = context["ti"].xcom_pull(task_ids="extract_sales")
    print(f"🧹 [transform_sales] {row_count}건 Null 제거 및 마트 집계 변환 성공")


with DAG(
    dag_id="sales_daily_pipeline",
    default_args=default_args,
    description="airflow tasks test 격리 디버깅 데모 DAG",
    schedule="@daily",
    start_date=datetime(2026, 8, 1),
    catchup=False,
    tags=["level1", "basics", "tasks-test"],
) as dag:

    extract = PythonOperator(task_id="extract_sales", python_callable=extract_sales)
    transform = PythonOperator(task_id="transform_sales", python_callable=transform_sales)

    extract >> transform


if __name__ == "__main__":
    print(f"✅ DAG 생성 완료: {dag.dag_id}")
    print("   👉 검증: airflow tasks test sales_daily_pipeline extract_sales 2026-08-30")
