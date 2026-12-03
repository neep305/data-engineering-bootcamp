#!/usr/bin/env python3
"""
Week 07 - Level 2 - 실습 02: ExternalTaskSensor 로 크로스 DAG 선후행 의존성 제어

하위(마케팅 집계) DAG 가 상위(원천 이벤트 ETL) DAG 의 특정 태스크 완료를 대기하도록 합니다.
두 DAG 의 data_interval 이 일치해야 하므로 스케줄을 맞추거나 execution_delta 를 지정합니다.

검증:
  airflow dags list        # 두 DAG(upstream_raw_event_ingestion / downstream_marketing_rollup) 등록 확인
  airflow tasks test downstream_marketing_rollup wait_for_upstream 2026-08-30
"""
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.empty import EmptyOperator
from airflow.operators.python import PythonOperator
from airflow.sensors.external_task import ExternalTaskSensor

default_args = {"owner": "data_engineer", "retries": 1, "retry_delay": timedelta(minutes=1)}
COMMON = dict(schedule="@daily", start_date=datetime(2026, 8, 1), catchup=False)

# ---- 상위 DAG: 원천 이벤트 수집 ----
with DAG(
    dag_id="upstream_raw_event_ingestion",
    default_args=default_args,
    description="상위 원천 이벤트 ETL",
    tags=["level2", "sensor", "cross-dag"],
    **COMMON,
) as upstream_dag:
    ingest = EmptyOperator(task_id="ingest_events")
    finish_upload = EmptyOperator(task_id="finish_s3_upload")
    ingest >> finish_upload

# ---- 하위 DAG: 상위 완료를 대기 후 집계 ----
with DAG(
    dag_id="downstream_marketing_rollup",
    default_args=default_args,
    description="상위 ETL 완료를 대기하는 마케팅 집계",
    tags=["level2", "sensor", "cross-dag"],
    **COMMON,
) as downstream_dag:

    wait_for_upstream = ExternalTaskSensor(
        task_id="wait_for_upstream",
        external_dag_id="upstream_raw_event_ingestion",
        external_task_id="finish_s3_upload",
        allowed_states=["success"],
        failed_states=["failed", "skipped"],
        poke_interval=30,
        timeout=60 * 60 * 2,   # 최대 2시간 대기
        mode="reschedule",
    )

    rollup = PythonOperator(
        task_id="rollup_marketing_kpi",
        python_callable=lambda **c: print("📊 [Rollup] 상위 완료 확인 후 마케팅 KPI 집계"),
    )

    wait_for_upstream >> rollup


if __name__ == "__main__":
    print(f"✅ DAG 2개 생성 완료: {upstream_dag.dag_id}, {downstream_dag.dag_id}")
