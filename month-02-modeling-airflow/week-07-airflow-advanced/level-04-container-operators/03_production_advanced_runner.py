#!/usr/bin/env python3
"""
Week 07 - Level 4 - 실습 03: Airflow Advanced 고급 패턴 전체 실습 자동화 마스터 러너
"""
import subprocess
import sys
import os

def run_task(path, title):
    print("\n" + "=" * 75)
    print(f"🚀 [실행 검증] {title}")
    print("=" * 75)
    result = subprocess.run([sys.executable, path], capture_output=True, text=True)
    print(result.stdout)
    if result.stderr:
        print(f"⚠️ Stderr: {result.stderr}")
    return result.returncode == 0

def main():
    base_dir = os.path.dirname(os.path.dirname(__file__))
    tasks = [
        ("level-01-branching-triggers/01_branch_python_operator.py", "Level 1-01: BranchPythonOperator"),
        ("level-01-branching-triggers/02_short_circuit_skip.py", "Level 1-02: ShortCircuitOperator"),
        ("level-01-branching-triggers/03_trigger_rules_all_done.py", "Level 1-03: Trigger Rules"),
        ("level-02-sensors-events/01_file_s3_sensor.py", "Level 2-01: File / S3 Sensor"),
        ("level-02-sensors-events/02_external_task_sensor.py", "Level 2-02: ExternalTaskSensor"),
        ("level-02-sensors-events/03_deferrable_operators.py", "Level 2-03: Deferrable Operator"),
        ("level-03-dynamic-dags/01_yaml_driven_dag_factory.py", "Level 3-01: Dynamic DAG Factory"),
        ("level-03-dynamic-dags/03_dynamic_task_mapping.py", "Level 3-03: Dynamic Task Mapping"),
        ("level-04-container-operators/01_docker_operator_dag.py", "Level 4-01: DockerOperator"),
        ("level-04-container-operators/02_k8s_pod_operator_spec.py", "Level 4-02: KubernetesPodOperator")
    ]

    success = 0
    for rel_path, title in tasks:
        full_path = os.path.join(base_dir, rel_path)
        if run_task(full_path, title):
            success += 1

    print("\n" + "=" * 75)
    print(f"🏁 Week 07 Airflow Advanced 전체 실습 완료: {success}/{len(tasks)} 성공")
    print("=" * 75)

if __name__ == "__main__":
    main()
