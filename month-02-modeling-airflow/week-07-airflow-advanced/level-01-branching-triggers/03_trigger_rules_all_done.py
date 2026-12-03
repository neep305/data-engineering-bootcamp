#!/usr/bin/env python3
"""
Week 07 - Level 1 - 실습 03: TriggerRule (all_done / one_success / none_failed_min_one_success)

TriggerRule 은 상위 태스크들의 상태 조합에 따라 하위 실행 여부를 결정합니다.
- all_done: 상위 성공/실패/스킵 무관 모두 종료되면 실행 → 임시자원 정리/로그 수집에 사용
- one_success: 상위 중 1개라도 성공하면 실행
- none_failed_min_one_success: 브랜치 합류 지점 표준 규칙

이 DAG 는 한쪽은 성공, 한쪽은 반드시 실패하도록 구성해 cleanup(all_done) 이
실패 여부와 무관하게 실행되는 것을 실제로 보여줍니다.

검증:
  airflow dags test trigger_rule_demo 2026-08-30
  # cleanup 태스크가 SUCCESS 로 실행됨(상위 실패에도 불구하고)
"""
from datetime import datetime, timedelta

from airflow import DAG
from airflow.exceptions import AirflowException
from airflow.operators.python import PythonOperator
from airflow.utils.trigger_rule import TriggerRule

default_args = {"owner": "data_engineer", "retries": 0}


def ok(**context):
    print("✅ [task] 정상 완료")


def fail(**context):
    raise AirflowException("의도된 실패 (TriggerRule 데모)")


def cleanup(**context):
    print("🧹 [cleanup:all_done] 상위 성공/실패와 무관하게 임시 자원 정리 실행")


with DAG(
    dag_id="trigger_rule_demo",
    default_args=default_args,
    description="TriggerRule all_done cleanup 데모",
    schedule="@daily",
    start_date=datetime(2026, 8, 1),
    catchup=False,
    tags=["level1", "trigger-rule"],
) as dag:

    task_a = PythonOperator(task_id="task_a_success", python_callable=ok)
    task_b = PythonOperator(task_id="task_b_fails", python_callable=fail)

    cleanup_task = PythonOperator(
        task_id="cleanup_all_done",
        python_callable=cleanup,
        trigger_rule=TriggerRule.ALL_DONE,  # 상위가 실패해도 무조건 실행
    )

    [task_a, task_b] >> cleanup_task


if __name__ == "__main__":
    print(f"✅ DAG 생성 완료: {dag.dag_id}")
