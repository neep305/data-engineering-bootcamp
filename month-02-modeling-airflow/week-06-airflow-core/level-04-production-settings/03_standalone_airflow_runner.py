#!/usr/bin/env python3
"""
Week 06 - Level 4 - 실습 03: Standalone Airflow DAG 파이프라인 E2E 런타임 검증기
"""
import subprocess
import sys
import os

def run_script(path, title):
    print("\n" + "=" * 75)
    print(f"🚀 [실행 검증] {title} ({path})")
    print("=" * 75)
    result = subprocess.run([sys.executable, path], capture_output=True, text=True)
    print(result.stdout)
    if result.stderr:
        print(f"⚠️ Stderr: {result.stderr}")
    return result.returncode == 0

def main():
    base_dir = os.path.dirname(os.path.dirname(__file__))
    
    tasks = [
        ("level-01-dag-basics/01_first_bash_python_dag.py", "Level 1-01: 기본 DAG 정의"),
        ("level-01-dag-basics/02_task_dependencies_bitshift.py", "Level 1-02: 비트시프트 의존성"),
        ("level-01-dag-basics/03_airflow_test_simulator.py", "Level 1-03: Task Test 시뮬레이터"),
        ("level-02-taskflow-xcom/01_taskflow_etl_pipeline.py", "Level 2-01: TaskFlow API ETL"),
        ("level-02-taskflow-xcom/02_explicit_xcom_push_pull.py", "Level 2-02: Explicit XCom"),
        ("level-02-taskflow-xcom/03_xcom_backend_mock_runner.py", "Level 2-03: Custom XCom Backend"),
        ("level-03-scheduling-backfill/01_logical_date_context.py", "Level 3-01: Logical Date 컨텍스트"),
        ("level-03-scheduling-backfill/02_catchup_and_backfill.py", "Level 3-02: Catchup & Backfill"),
        ("level-03-scheduling-backfill/03_cron_interval_simulator.py", "Level 3-03: Cron 표현식 파서"),
        ("level-04-production-settings/01_connections_and_variables.py", "Level 4-01: Connections & Variables"),
        ("level-04-production-settings/02_sla_failure_callback.py", "Level 4-02: Failure Callback Alert")
    ]

    success_count = 0
    for rel_path, title in tasks:
        full_path = os.path.join(base_dir, rel_path)
        if run_script(full_path, title):
            success_count += 1

    print("\n" + "=" * 75)
    print(f"🏁 Week 06 Airflow Core 전체 실습 검증 완료: {success_count}/{len(tasks)} 성공")
    print("=" * 75)

if __name__ == "__main__":
    main()
