#!/usr/bin/env python3
"""
Week 07 - Level 2 - 실습 01: FileSensor 폴링 & 타임아웃 방어 (mode='reschedule')

FileSensor 는 지정 경로에 파일이 나타날 때까지 poke_interval 마다 확인합니다.
- timeout 초과 시 AirflowSensorTimeout 으로 FAILED 처리하여 무한 대기를 방지합니다.
- mode='reschedule' 은 대기 중 워커 슬롯을 반납하여 Worker Starvation 을 예방합니다.

FileSensor 는 fs_default 연결의 base 경로 하위를 감시합니다. 로컬 검증:
  export AIRFLOW_CONN_FS_DEFAULT='fs://?path=/tmp'
  touch /tmp/daily_revenue_data.csv
  airflow tasks test file_arrival_sensor wait_for_file 2026-08-30
"""
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.sensors.filesystem import FileSensor

default_args = {"owner": "data_engineer", "retries": 1, "retry_delay": timedelta(minutes=1)}


def process_arrived_file(**context):
    print("📄 [Process] 도착한 파일을 읽어 스테이징 적재 시작")


with DAG(
    dag_id="file_arrival_sensor",
    default_args=default_args,
    description="FileSensor 파일 도착 감지 (reschedule 모드)",
    schedule="@daily",
    start_date=datetime(2026, 8, 1),
    catchup=False,
    tags=["level2", "sensor", "file"],
) as dag:

    wait_for_file = FileSensor(
        task_id="wait_for_file",
        fs_conn_id="fs_default",
        filepath="daily_revenue_data.csv",  # fs_default base 경로 기준 상대 경로
        poke_interval=10,       # 10초마다 확인
        timeout=60 * 5,         # 5분 내 미도착 시 FAILED
        mode="reschedule",      # 대기 중 워커 슬롯 반납
    )

    process = PythonOperator(task_id="process_file", python_callable=process_arrived_file)

    wait_for_file >> process


if __name__ == "__main__":
    print(f"✅ DAG 생성 완료: {dag.dag_id} (sensor mode='reschedule', timeout=5m)")
