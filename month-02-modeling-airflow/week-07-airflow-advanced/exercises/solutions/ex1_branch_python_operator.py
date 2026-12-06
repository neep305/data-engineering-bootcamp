#!/usr/bin/env python3
"""
[Week 07 Level 1 과제 정답] 레슨 파일에 이미 정답(trigger_rule=NONE_FAILED_MIN_ONE_SUCCESS)이 반영되어 있습니다.
기본값 all_success 였다면 SKIPPED 상위 때문에 aggregate_results 도 SKIPPED 됩니다.
Week 07 - Level 1 - 실습 01: BranchPythonOperator 런타임 조건부 경로 분기

BranchPythonOperator 의 콜러블은 **다음에 실행할 task_id(들)** 를 반환하고, 선택되지 않은
경로의 태스크는 자동으로 SKIPPED 처리됩니다. 여기서는 재현 가능한 검증을 위해 난수가 아니라
logical_date 기반 결정적 분기를 사용합니다.

합류(aggregate) 태스크는 스킵된 상위가 있어도 실행되도록 trigger_rule 을 지정합니다.

검증 (실제 SKIPPED / 실행 경로 확인):
  airflow tasks test branch_source_selection choose_source 2026-08-30
  airflow dags test  branch_source_selection 2026-08-30
"""
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.empty import EmptyOperator
from airflow.operators.python import BranchPythonOperator, PythonOperator
from airflow.utils.trigger_rule import TriggerRule

SOURCES = ["fetch_from_api", "fetch_from_s3", "fetch_from_sftp"]

default_args = {"owner": "data_engineer", "retries": 1, "retry_delay": timedelta(minutes=1)}


def choose_source(**context):
    """logical_date 의 일(day) 값으로 결정적으로 분기 대상 task_id 를 반환."""
    day = context["data_interval_start"].day
    chosen = SOURCES[day % len(SOURCES)]
    print(f"🔀 [Branch] day={day} → '{chosen}' 경로 선택 (나머지는 SKIPPED)")
    return chosen


def _fetch(name: str, **context):
    print(f"📥 [{name}] 해당 원천에서 데이터 수집")


def aggregate(**context):
    print("🔗 [Aggregate] 선택된 원천 결과를 통합 (스킵된 경로 무시)")


with DAG(
    dag_id="branch_source_selection",
    default_args=default_args,
    description="BranchPythonOperator 조건부 경로 분기",
    schedule="@daily",
    start_date=datetime(2026, 8, 1),
    catchup=False,
    tags=["level1", "branching"],
) as dag:

    start = EmptyOperator(task_id="start")
    branch = BranchPythonOperator(task_id="choose_source", python_callable=choose_source)

    fetches = [
        PythonOperator(task_id=name, python_callable=_fetch, op_kwargs={"name": name})
        for name in SOURCES
    ]

    # 합류 지점: 스킵된 상위가 있어도 최소 1개 성공이면 실행
    aggregate_results = PythonOperator(
        task_id="aggregate_results",
        python_callable=aggregate,
        trigger_rule=TriggerRule.NONE_FAILED_MIN_ONE_SUCCESS,
    )

    start >> branch >> fetches >> aggregate_results


if __name__ == "__main__":
    print(f"✅ DAG 생성 완료: {dag.dag_id} (branches={SOURCES})")
