#!/usr/bin/env python3
"""
Week 07 - Level 4 - 실습 02: KubernetesPodOperator 스펙 및 CPU/Memory 리소스 격리 설계
"""
import json

def define_k8s_pod_spec():
    pod_spec = {
        "apiVersion": "v1",
        "kind": "Pod",
        "metadata": {
            "name": "airflow-spark-submit-task-{{ ds_nodash }}",
            "namespace": "data-engineering"
        },
        "spec": {
            "containers": [
                {
                    "name": "spark-driver-container",
                    "image": "bitnami/spark:3.5.0",
                    "resources": {
                        "requests": {"cpu": "2000m", "memory": "4Gi"},
                        "limits": {"cpu": "4000m", "memory": "8Gi"}
                    },
                    "env": [
                        {"name": "SPARK_MASTER_URL", "value": "k8s://https://kubernetes.default.svc"},
                        {"name": "LOGICAL_DATE", "value": "2026-08-30"}
                    ]
                }
            ],
            "restartPolicy": "Never"
        }
    }

    print("=" * 75)
    print("🚀 [KubernetesPodOperator] K8s 클러스터 파드 기반 동적 스케일링 스펙")
    print("=" * 75)
    print(json.dumps(pod_spec, indent=2))
    print("\n💡 엔터프라이즈 장점: 각 태스크가 K8s 파드로 독립 실행되므로 Airflow 워커 장애가 전파되지 않고,")
    print("   태스크마다 CPU/메모리(limits)를 정밀 제어할 수 있습니다.")

def main():
    define_k8s_pod_spec()
    print("\n🎉 Level 4 - 02 실습 완료!")

if __name__ == "__main__":
    main()
