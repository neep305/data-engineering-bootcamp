#!/usr/bin/env python3
"""
Week 07 - Level 1 - 실습 02: ShortCircuitOperator 로 신규 데이터 없을 때 조기 차단

ShortCircuitOperator 의 콜러블이 False 를 반환하면 **모든 하위 태스크가 SKIPPED** 됩니다.
불필요한 컴퓨팅 비용을 아끼는 대표적 게이트 패턴입니다.

검증:
  # 신규 데이터 있음 → 하위 진행
  airflow tasks test shortcircuit_gate check_new_data 2026-08-30
  airflow dags test  shortcircuit_gate 2026-08-30
"""
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.empty import EmptyOperator
from airflow.operators.python import PythonOperator, ShortCircuitOperator

default_args = {"owner": "data_engineer", "retries": 1, "retry_delay": timedelta(minutes=1)}


def check_new_data(**context):
    """신규 파일 수를 조회. 0이면 False 를 반환하여 하위 전체 SKIP."""
    # 데모: 짝수 날짜에는 신규 데이터가 있다고 가정 (결정적 검증용)
    new_file_count = 5 if context["data_interval_start"].day % 2 == 0 else 0
    print(f"🔍 [ShortCircuit] 신규 파일 {new_file_count}건")
    proceed = new_file_count > 0
    print("  🟢 진행" if proceed else "  🛑 신규 데이터 없음 → 하위 태스크 전부 SKIP")
    return proceed


def process(**context):
    print("⚙️ [Process] 신규 데이터 처리 및 마트 적재")


with DAG(
    dag_id="shortcircuit_gate",
    default_args=default_args,
    description="ShortCircuitOperator 조기 차단 게이트",
    schedule="@daily",
    start_date=datetime(2026, 8, 1),
    catchup=False,
    tags=["level1", "branching", "shortcircuit"],
) as dag:

    gate = ShortCircuitOperator(task_id="check_new_data", python_callable=check_new_data)
    run = PythonOperator(task_id="process_data", python_callable=process)
    done = EmptyOperator(task_id="done")

    gate >> run >> done


if __name__ == "__main__":
    print(f"✅ DAG 생성 완료: {dag.dag_id}")
