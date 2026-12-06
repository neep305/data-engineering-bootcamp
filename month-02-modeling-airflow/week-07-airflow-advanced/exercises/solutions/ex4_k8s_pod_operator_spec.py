#!/usr/bin/env python3
"""
Week 07 - Level 4 - 실습 02: KubernetesPodOperator 로 파드 격리 & 리소스 제어

KubernetesPodOperator 는 태스크마다 독립 K8s 파드를 띄워 CPU/메모리 requests/limits 를
정밀 제어합니다. 워커 장애가 태스크로 전파되지 않고 태스크별 스케일링이 가능합니다.
(apache-airflow-providers-cncf-kubernetes 필요)

⚠️ 본 파일은 DAG 파싱/스펙 정합성으로 검증합니다(라이브 파드 실행 아님).
   실제 실행에는 K8s 클러스터와 kube config 가 필요하며, 파싱 검증만으로도
   오퍼레이터 스펙을 안전하게 작성/리뷰할 수 있습니다.
검증:
  airflow dags list | grep k8s_pod_spark_dag
"""
from datetime import datetime, timedelta

from kubernetes.client import models as k8s

from airflow import DAG
from airflow.providers.cncf.kubernetes.operators.pod import KubernetesPodOperator

default_args = {"owner": "data_platform", "retries": 2, "retry_delay": timedelta(minutes=3)}

# requests/limits 는 여기서 한 번에 조정 (대용량 처리 시 8Gi/16Gi 등으로 상향)
POD_RESOURCES = k8s.V1ResourceRequirements(
    requests={"cpu": "2000m", "memory": "8Gi"},   # [과제 정답] 4Gi → 8Gi
    limits={"cpu": "4000m", "memory": "16Gi"},    # [과제 정답] 8Gi → 16Gi (requests ≤ limits 유지)
)


with DAG(
    dag_id="k8s_pod_spark_dag",
    default_args=default_args,
    description="KubernetesPodOperator 파드 격리 & 리소스 제어",
    schedule="0 5 * * *",
    start_date=datetime(2026, 8, 1),
    catchup=False,
    tags=["level4", "kubernetes", "isolation"],
) as dag:

    spark_submit = KubernetesPodOperator(
        task_id="spark_submit_on_k8s",
        name="airflow-spark-submit",   # 파드명 접미사는 random_name_suffix=True 로 자동 부여
        random_name_suffix=True,
        namespace="data-engineering",
        image="bitnami/spark:3.5.0",
        cmds=["bash", "-c"],
        arguments=["spark-submit --master local[*] /opt/jobs/daily_agg.py --date {{ ds }}"],
        container_resources=POD_RESOURCES,
        env_vars={"LOGICAL_DATE": "{{ ds }}"},
        is_delete_operator_pod=True,   # 완료 후 파드 자동 삭제
        get_logs=True,
    )


if __name__ == "__main__":
    print(f"✅ DAG 생성 완료: {dag.dag_id}")
    op = dag.get_task("spark_submit_on_k8s")
    print(f"   image={op.image}, requests={POD_RESOURCES.requests}, limits={POD_RESOURCES.limits}")
