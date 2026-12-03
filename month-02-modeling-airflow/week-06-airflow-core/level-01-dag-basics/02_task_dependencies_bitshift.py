#!/usr/bin/env python3
"""
Week 06 - Level 1 - 실습 02: 비트시프트 연산자(>>, <<) 기반 Fan-out / Fan-in 병렬 의존성

실제 Airflow DAG 입니다. 스케줄러/웹서버 없이도 아래 명령으로 검증할 수 있습니다.
  export AIRFLOW_HOME=~/airflow_scratch && airflow db migrate
  airflow tasks test level01_task_dependencies extract_users 2026-08-01
  airflow dags show level01_task_dependencies   # 의존성 그래프 확인
"""
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.empty import EmptyOperator
from airflow.operators.python import PythonOperator

default_args = {
    "owner": "data_engineer",
    "retries": 1,
    "retry_delay": timedelta(minutes=1),
}


def _extract(source: str, **context):
    print(f"📥 [Extract] '{source}' 원천에서 데이터 추출 완료")


def _join_transform(**context):
    print("🔗 [Transform] 3개 원천 데이터를 조인/정제하여 통합 마트 생성")


def _load(**context):
    print("💾 [Load] 데이터 웨어하우스 적재 완료")


with DAG(
    dag_id="level01_task_dependencies",
    default_args=default_args,
    description="비트시프트 연산자 기반 Fan-out/Fan-in 병렬 의존성",
    schedule="0 6 * * *",
    start_date=datetime(2026, 8, 1),
    catchup=False,
    tags=["level1", "basics", "dependencies"],
) as dag:

    start = EmptyOperator(task_id="start")

    # Fan-out: 3개 추출 태스크를 병렬 실행
    extract_users = PythonOperator(
        task_id="extract_users",
        python_callable=_extract,
        op_kwargs={"source": "users_db"},
    )
    extract_orders = PythonOperator(
        task_id="extract_orders",
        python_callable=_extract,
        op_kwargs={"source": "orders_db"},
    )
    extract_products = PythonOperator(
        task_id="extract_products",
        python_callable=_extract,
        op_kwargs={"source": "products_api"},
    )

    join_transform = PythonOperator(task_id="join_transform", python_callable=_join_transform)
    load_warehouse = PythonOperator(task_id="load_warehouse", python_callable=_load)
    end = EmptyOperator(task_id="end")

    # start ➔ [3개 추출 병렬] ➔ join_transform ➔ load_warehouse ➔ end
    start >> [extract_users, extract_orders, extract_products] >> join_transform >> load_warehouse >> end


if __name__ == "__main__":
    # 파싱 검증용 요약 출력 (실제 실행은 airflow tasks test 로 수행)
    print(f"✅ DAG 생성 완료: {dag.dag_id}")
    print(f"   태스크 수: {len(dag.tasks)}")
    print(f"   'join_transform' 상위(Fan-in): {sorted(dag.get_task('join_transform').upstream_task_ids)}")
    print(f"   'start' 하위(Fan-out): {sorted(dag.get_task('start').downstream_task_ids)}")
