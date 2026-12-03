#!/usr/bin/env python3
"""
Week 06 - Level 3 - 실습 02: catchup 과 CLI Backfill 실제 동작

이 파일은 **catchup=True + 과거 start_date** 로 설정된 실제 DAG 입니다.
따라서 `airflow dags backfill` 명령으로 과거 특정 구간의 DagRun 을 실제로 생성/실행할 수 있습니다.

검증 (실제 여러 개의 과거 DagRun 이 SUCCESS 로 생성됨):
  airflow dags backfill -s 2026-08-01 -e 2026-08-04 catchup_backfill_demo
  airflow dags list-runs -d catchup_backfill_demo

⚠️ 프로덕션 신규 배포 시에는 과거 DagRun 폭주를 막기 위해 catchup=False 를 기본으로 하고,
   과거 복구가 필요할 때만 위 backfill 명령으로 구간을 통제 실행하는 것이 표준입니다.
"""
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.python import PythonOperator

default_args = {"owner": "data_engineer", "retries": 1, "retry_delay": timedelta(minutes=1)}


def process_partition(**context):
    ds = context["ds"]
    print(f"🟢 [Backfill Run] logical_date={ds} 파티션 처리 완료 (멱등)")


with DAG(
    dag_id="catchup_backfill_demo",
    default_args=default_args,
    description="catchup=True + 과거 start_date 로 CLI backfill 데모",
    schedule="@daily",
    start_date=datetime(2026, 8, 1),
    catchup=True,  # backfill 데모를 위해 의도적으로 True (프로덕션 기본은 False 권장)
    max_active_runs=1,  # 과거 구간을 순차 실행하여 폭주 방지
    tags=["level3", "backfill"],
) as dag:

    run = PythonOperator(task_id="process_partition", python_callable=process_partition)


if __name__ == "__main__":
    print(f"✅ DAG 생성 완료: {dag.dag_id} (catchup={dag.catchup}, max_active_runs={dag.max_active_runs})")
    print("   👉 검증: airflow dags backfill -s 2026-08-01 -e 2026-08-04 catchup_backfill_demo")
