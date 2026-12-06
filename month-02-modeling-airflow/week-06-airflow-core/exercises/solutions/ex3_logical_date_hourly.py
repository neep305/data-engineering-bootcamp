#!/usr/bin/env python3
"""
Week 06 - Level 3 - 실습 01: Logical Date & Data Interval 컨텍스트를 이용한 멱등 증분 쿼리

[Week 06 Level 3 과제 정답] schedule="@hourly" 로 바꾸고 data_interval_end - data_interval_start 를 계산/출력

Airflow는 각 DagRun에 실행 컨텍스트(logical_date, data_interval_start/end)를 주입합니다.
증분 배치는 반드시 이 구간 값을 WHERE 절에 넣어 **멱등(idempotent)** 하게 작성해야 재실행/백필이 안전합니다.

검증 (실제 컨텍스트 값이 로그에 출력됨):
  airflow tasks test logical_date_context render_incremental_sql 2026-08-30
"""
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.python import PythonOperator

default_args = {"owner": "data_engineer", "retries": 1, "retry_delay": timedelta(minutes=1)}


def render_incremental_sql(**context):
    """실제 주입되는 실행 컨텍스트로 멱등 증분 쿼리를 렌더링."""
    dis = context["data_interval_start"]
    die = context["data_interval_end"]
    print(f"📅 logical_date (ds)        : {context['ds']}")
    print(f"📦 data_interval_start       : {dis.isoformat()}")
    print(f"📦 data_interval_end         : {die.isoformat()}")
    interval = die - dis
    print(f"⏱️ data interval 길이        : {interval.total_seconds():.0f}초 ({interval.total_seconds() / 3600:g}시간)")
    sql = (
        "SELECT order_id, amount, ordered_at FROM raw_orders\n"
        f"WHERE ordered_at >= '{dis.strftime('%Y-%m-%d %H:%M:%S')}'\n"
        f"  AND ordered_at <  '{die.strftime('%Y-%m-%d %H:%M:%S')}';"
    )
    print("📄 렌더링된 멱등 증분 SQL:\n" + sql)


with DAG(
    dag_id="logical_date_context",
    default_args=default_args,
    description="Logical Date / Data Interval 기반 멱등 증분 쿼리",
    schedule="@hourly",  # 매시 정각: 구간 길이 = 1시간
    start_date=datetime(2026, 8, 1),
    catchup=False,
    tags=["level3", "scheduling", "idempotent"],
) as dag:

    # Jinja 매크로로 실행 컨텍스트를 직접 템플릿에 주입하는 예시 (BashOperator)
    show_macros = BashOperator(
        task_id="show_templated_macros",
        bash_command=(
            'echo "ds={{ ds }} | interval=[{{ data_interval_start }} ~ {{ data_interval_end }}]"'
        ),
    )

    render_sql = PythonOperator(task_id="render_incremental_sql", python_callable=render_incremental_sql)

    show_macros >> render_sql


if __name__ == "__main__":
    print(f"✅ DAG 생성 완료: {dag.dag_id}")
