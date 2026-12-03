#!/usr/bin/env python3
"""
Week 07 - Level 4 - 실습 01: DockerOperator 로 패키지 충돌 완벽 격리

DockerOperator 는 태스크를 Airflow 워커가 아닌 **독립 컨테이너**에서 실행합니다.
무거운 ML 라이브러리나 특정 Python/C 의존성을 워커에 설치하지 않고 이미지로 격리합니다.
(apache-airflow-providers-docker 필요)

⚠️ 본 파일은 DAG 파싱/오퍼레이터 설정의 정합성으로 검증합니다(라이브 컨테이너 실행 아님).
   실제 실행에는 docker 데몬과 docker_default 연결이 필요합니다. 이는 프로덕션에서
   오퍼레이터를 작성/리뷰하는 표준적이고 정당한 방식입니다.
검증:
  airflow dags list | grep docker_isolated_ml_dag       # 등록 확인 (파싱 오류 0건)
"""
from datetime import datetime, timedelta

from docker.types import Mount

from airflow import DAG
from airflow.providers.docker.operators.docker import DockerOperator

default_args = {"owner": "ml_platform", "retries": 2, "retry_delay": timedelta(minutes=3)}


with DAG(
    dag_id="docker_isolated_ml_dag",
    default_args=default_args,
    description="DockerOperator 컨테이너 격리 실행",
    schedule="0 4 * * *",
    start_date=datetime(2026, 8, 1),
    catchup=False,
    tags=["level4", "docker", "isolation"],
) as dag:

    run_inference = DockerOperator(
        task_id="run_legacy_ml_inference",
        image="company-ml-model:v1.4.2",
        command="python run_inference.py --input /data/input.parquet --date {{ ds }}",
        api_version="auto",
        docker_url="unix://var/run/docker.sock",   # 호스트 docker 소켓
        network_mode="bridge",
        auto_remove="success",                       # 성공 시 컨테이너 자동 정리
        mount_tmp_dir=False,
        mounts=[Mount(source="/data/ml", target="/data", type="bind")],
        environment={"APP_ENV": "production", "BATCH_DATE": "{{ ds }}"},
    )


if __name__ == "__main__":
    print(f"✅ DAG 생성 완료: {dag.dag_id}")
    op = dag.get_task("run_legacy_ml_inference")
    print(f"   image={op.image}, auto_remove={op.auto_remove}")
