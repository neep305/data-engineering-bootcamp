#!/usr/bin/env python3
"""
Week 07 - Level 2 - 실습 03: Deferrable Operator & @task.sensor (워커 슬롯 0% 대기)

Deferrable Operator 는 I/O 대기를 비동기 Triggerer 데몬에 위임하여, 단 1개의 Triggerer
프로세스로 수천 개의 센서를 **워커 슬롯 점유율 0%** 로 대기시킬 수 있습니다.

- DateTimeSensorAsync : 특정 시각까지 대기하는 대표적 내장 deferrable 센서
- @task.sensor        : TaskFlow 스타일 커스텀 poke 센서 (PokeReturnValue 로 XCom 반환)

Triggerer 데몬은 실제 완료를 위해 별도 실행이 필요합니다:
  airflow triggerer
검증(파싱/등록):
  airflow dags show deferrable_sensor_demo
"""
from datetime import datetime, timedelta

from airflow import DAG
from airflow.decorators import task
from airflow.sensors.date_time import DateTimeSensorAsync
from airflow.sensors.base import PokeReturnValue

default_args = {"owner": "data_engineer", "retries": 1, "retry_delay": timedelta(minutes=1)}


with DAG(
    dag_id="deferrable_sensor_demo",
    default_args=default_args,
    description="Deferrable(Async) 센서 및 @task.sensor 데모",
    schedule="@daily",
    start_date=datetime(2026, 8, 1),
    catchup=False,
    tags=["level2", "sensor", "deferrable"],
) as dag:

    # 1) 내장 deferrable 센서: data_interval_end + 5분까지 비동기 대기 (워커 슬롯 미점유)
    wait_until = DateTimeSensorAsync(
        task_id="wait_until_target_time",
        target_time="{{ data_interval_end + macros.timedelta(minutes=5) }}",
    )

    # 2) TaskFlow 커스텀 poke 센서: 조건 충족 시 값을 XCom 으로 반환
    @task.sensor(task_id="poll_partition_ready", poke_interval=30, timeout=3600, mode="reschedule")
    def poll_partition_ready() -> PokeReturnValue:
        partition_ready = True  # 실무: 외부 API/메타스토어 조회
        print(f"👀 [@task.sensor] 파티션 준비 여부={partition_ready}")
        return PokeReturnValue(is_done=partition_ready, xcom_value={"partition": "2026-08-30"})

    wait_until >> poll_partition_ready()


if __name__ == "__main__":
    print(f"✅ DAG 생성 완료: {dag.dag_id} (DateTimeSensorAsync + @task.sensor)")
