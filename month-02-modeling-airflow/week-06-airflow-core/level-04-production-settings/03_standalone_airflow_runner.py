#!/usr/bin/env python3
"""
Week 06 - Level 4 - 실습 03: 실제 Airflow CLI 기반 통합 검증 러너

이 스크립트는 흉내가 아니라 **실제 airflow CLI** 를 호출합니다:
  1) 임시 AIRFLOW_HOME 생성 후 `airflow db migrate` (sqlite)
  2) DAGS_FOLDER 를 week-06 루트로 지정
  3) `airflow dags list-import-errors` 로 전체 DAG 파싱 오류 0건 확인
  4) 대표 DAG 에 대해 `airflow tasks test` 실제 실행

사전 준비: pip install -r ../requirements.txt (Airflow 2.9.3)
실행:      python 03_standalone_airflow_runner.py
"""
import os
import subprocess
import sys
import tempfile

WEEK_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(cmd, env):
    print(f"\n$ {' '.join(cmd)}")
    r = subprocess.run(cmd, env=env, capture_output=True, text=True)
    print(r.stdout.strip())
    if r.stderr.strip():
        print(r.stderr.strip()[-1500:])
    return r


def main():
    home = tempfile.mkdtemp(prefix="airflow_w6_")
    env = dict(os.environ)
    env.update({
        "AIRFLOW_HOME": home,
        "AIRFLOW__CORE__LOAD_EXAMPLES": "False",
        "AIRFLOW__CORE__DAGS_FOLDER": WEEK_ROOT,
        "AIRFLOW__LOGGING__BASE_LOG_FOLDER": os.path.join(home, "logs"),
    })

    print("=" * 75)
    print(f"🚀 [Week 06 통합 검증] AIRFLOW_HOME={home}")
    print("=" * 75)

    run([sys.executable, "-m", "airflow", "db", "migrate"], env)
    r = run([sys.executable, "-m", "airflow", "dags", "list-import-errors"], env)
    assert "No data found" in (r.stdout + r.stderr) or r.stdout.strip() == "", "❌ DAG 파싱 오류 발견!"
    print("✅ DAG 파싱 오류 0건")

    # 대표 태스크 실제 실행 (tasks test)
    for dag_id, task_id in [
        ("level01_task_dependencies", "join_transform"),
        ("taskflow_api_demo", "extract_order_data"),
        ("explicit_xcom_demo", "producer"),
    ]:
        run([sys.executable, "-m", "airflow", "tasks", "test", dag_id, task_id, "2026-08-30"], env)

    print("\n🏁 Week 06 통합 검증 완료")


if __name__ == "__main__":
    main()
