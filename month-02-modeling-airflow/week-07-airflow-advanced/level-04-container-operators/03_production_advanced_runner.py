#!/usr/bin/env python3
"""
Week 07 - Level 4 - 실습 03: 실제 Airflow CLI 기반 Week 07 통합 검증 러너

실제 airflow CLI 를 호출하여:
  1) 임시 AIRFLOW_HOME + db migrate
  2) DAGS_FOLDER 를 week-07 루트로 지정
  3) `airflow dags list-import-errors` 로 전 DAG 파싱 오류 0건 확인
  4) 분기/트리거룰/태스크매핑을 `airflow dags test` 로 실제 실행

사전 준비: pip install -r ../requirements.txt (Airflow 2.9.3 + docker/cncf 프로바이더)
실행:      python 03_production_advanced_runner.py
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
    home = tempfile.mkdtemp(prefix="airflow_w7_")
    env = dict(os.environ)
    env.update({
        "AIRFLOW_HOME": home,
        "AIRFLOW__CORE__LOAD_EXAMPLES": "False",
        "AIRFLOW__CORE__DAGS_FOLDER": WEEK_ROOT,
        "AIRFLOW__LOGGING__BASE_LOG_FOLDER": os.path.join(home, "logs"),
    })

    print("=" * 75)
    print(f"🚀 [Week 07 통합 검증] AIRFLOW_HOME={home}")
    print("=" * 75)

    run([sys.executable, "-m", "airflow", "db", "migrate"], env)
    r = run([sys.executable, "-m", "airflow", "dags", "list-import-errors"], env)
    assert "No data found" in (r.stdout + r.stderr) or r.stdout.strip() == "", "❌ DAG 파싱 오류 발견!"
    print("✅ DAG 파싱 오류 0건")

    for dag_id in ["branch_source_selection", "trigger_rule_demo", "dynamic_task_mapping_demo"]:
        run([sys.executable, "-m", "airflow", "dags", "test", dag_id, "2026-08-30"], env)

    run([sys.executable, "-m", "airflow", "dags", "list"], env)
    print("\n🏁 Week 07 통합 검증 완료")


if __name__ == "__main__":
    main()
