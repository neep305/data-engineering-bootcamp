#!/usr/bin/env python3
"""
Week 11 - Level 3: 데이터 품질 테스트 러너 (REAL dbt test)

실제 `dbt test`를 실행하여 schema.yml의 Generic Tests(unique / not_null /
accepted_values)와 tests/assert_total_amount_positive.sql Singular Test를
DuckDB 상에서 검증합니다. 테스트 정의를 바꾸면 결과가 실제로 달라집니다.
"""
import os
import subprocess
import sys

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run_dbt(args, check=True):
    cmd = ["dbt"] + args + ["--profiles-dir", PROJECT_DIR]
    print(f"\n$ {' '.join(cmd)} (cwd={PROJECT_DIR})\n")
    result = subprocess.run(cmd, cwd=PROJECT_DIR, capture_output=True, text=True)
    print(result.stdout)
    if check and result.returncode != 0:
        print(result.stderr, file=sys.stderr)
        raise SystemExit(f"dbt {' '.join(args)} 실패 (exit {result.returncode})")
    return result


def main():
    print("=" * 75)
    print("🧪 [dbt test] Generic & Singular 데이터 품질 테스트 (실제 dbt CLI)")
    print("=" * 75)

    # 테스트 대상 모델이 존재하도록 먼저 seed + run
    run_dbt(["seed", "--full-refresh"])
    run_dbt(["run"])

    # 실제 데이터 품질 테스트 (실패 시 exit code != 0)
    result = run_dbt(["test"], check=False)

    if result.returncode == 0:
        print("\n🎉 모든 dbt 데이터 품질 테스트 통과 (0 errors)")
    else:
        print("\n🚨 일부 dbt 테스트가 실패했습니다. 위 로그의 위반 데이터를 확인하세요.")
        raise SystemExit(result.returncode)


if __name__ == "__main__":
    main()
