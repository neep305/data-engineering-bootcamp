#!/usr/bin/env python3
"""
Week 06 - Level 1 - 실습 01: 기본 DAG 구조와 BashOperator & PythonOperator

[Week 06 Level 1 과제 정답] retries=3, retry_delay=2분 (default_args 로 모든 태스크에 일괄 적용)
"""
from datetime import datetime, timedelta

try:
    from airflow import DAG
    from airflow.operators.bash import BashOperator
    from airflow.operators.python import PythonOperator
    from airflow.operators.empty import EmptyOperator
except ImportError:
    # Airflow 미설치 환경을 위한 시뮬레이션 Mock 클래스
    class DAG:
        def __init__(self, dag_id, schedule=None, default_args=None, start_date=None, catchup=False, tags=None):
            self.dag_id = dag_id
            self.tasks = []
        def __enter__(self): return self
        def __exit__(self, *args): pass
    class BaseOperator:
        def __init__(self, task_id, **kwargs):
            self.task_id = task_id
            self.downstream = []
        def __rshift__(self, other):
            self.downstream.append(other)
            return other
    class BashOperator(BaseOperator):
        def __init__(self, task_id, bash_command, **kwargs): super().__init__(task_id)
    class PythonOperator(BaseOperator):
        def __init__(self, task_id, python_callable, op_kwargs=None, **kwargs): super().__init__(task_id)
    class EmptyOperator(BaseOperator): pass

default_args = {
    'owner': 'data_engineer',
    'depends_on_past': False,
    'retries': 3,                          # 일시 장애 대비 최대 3회 재시도
    'retry_delay': timedelta(minutes=2),   # 재시도 사이 2분 대기
}

def extract_sales_summary(**kwargs):
    print("🐍 [PythonOperator] 영업 데이터 집계 파이썬 함수 실행 완료 (150건 집계)")

# DAG 정의
with DAG(
    dag_id='level01_first_bash_python_dag',
    default_args=default_args,
    description='기본 Bash & Python Operator 파이프라인',
    schedule='0 6 * * *',  # 매일 아침 06:00
    start_date=datetime(2026, 8, 1),
    catchup=False,
    tags=['level1', 'basics']
) as dag:

    start_task = EmptyOperator(task_id='start_pipeline')

    check_disk_task = BashOperator(
        task_id='check_storage_space',
        bash_command='df -h | head -n 5'
    )

    process_data_task = PythonOperator(
        task_id='extract_sales_summary',
        python_callable=extract_sales_summary
    )

    end_task = EmptyOperator(task_id='end_pipeline')

    # 비트시프트 연산자(>>)를 활용한 의존성 정의
    start_task >> check_disk_task >> process_data_task >> end_task

if __name__ == "__main__":
    print(f"✅ DAG 생성 완료: {dag.dag_id}")
    print("  - 태스크 흐름: start_pipeline ➔ check_storage_space ➔ extract_sales_summary ➔ end_pipeline")
    extract_sales_summary()
    print("🎉 Level 1 - 01 실습 완료!")
