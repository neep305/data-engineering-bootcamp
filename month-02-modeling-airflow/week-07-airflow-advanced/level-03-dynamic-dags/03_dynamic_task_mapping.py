#!/usr/bin/env python3
"""
Week 07 - Level 3 - 실습 03: Dynamic Task Mapping (.expand()) 런타임 가변 병렬화

Airflow 2.3+ 의 Dynamic Task Mapping 은 런타임에 결정되는 리스트 길이만큼
매핑된 TaskInstance 를 자동 생성합니다. 파티션 파일 수가 실행 때마다 달라져도
코드 수정 없이 병렬 처리됩니다.

검증 (파일 수만큼 매핑 인스턴스가 생성/실행됨):
  airflow dags test dynamic_task_mapping_demo 2026-08-30
"""
from datetime import datetime, timedelta

from airflow import DAG
from airflow.decorators import task

default_args = {"owner": "data_engineer", "retries": 1, "retry_delay": timedelta(minutes=1)}


@task
def discover_partition_files() -> list:
    files = [f"s3://raw-bucket/year=2026/part-0{i}.parquet" for i in range(1, 5)]
    print(f"🔍 [Discover] 런타임 감지 파일 {len(files)}개")
    return files


@task
def process_single_file(file_uri: str) -> int:
    name = file_uri.split("/")[-1]
    rows = len(name) * 1000  # 데모용 처리 결과
    print(f"⚡ [Mapped] {name} 처리 완료 ({rows}건)")
    return rows


@task
def summarize(results: list):
    print(f"📊 [Summary] 매핑 태스크 {len(results)}개 합계 = {sum(results):,}건")


with DAG(
    dag_id="dynamic_task_mapping_demo",
    default_args=default_args,
    description=".expand() 기반 런타임 가변 태스크 매핑",
    schedule="@daily",
    start_date=datetime(2026, 8, 1),
    catchup=False,
    tags=["level3", "dynamic", "task-mapping"],
) as dag:

    files = discover_partition_files()
    # 파일 리스트 길이만큼 process_single_file 매핑 인스턴스 자동 생성
    counts = process_single_file.expand(file_uri=files)
    summarize(counts)


if __name__ == "__main__":
    print(f"✅ DAG 생성 완료: {dag.dag_id}")
