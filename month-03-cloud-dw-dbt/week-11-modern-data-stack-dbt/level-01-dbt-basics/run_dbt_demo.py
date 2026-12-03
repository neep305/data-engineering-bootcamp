#!/usr/bin/env python3
"""
Week 11 - Level 1: dbt Staging 모델 실행 러너 (REAL dbt CLI)

이 스크립트는 SQL을 재구현하지 않습니다. 실제 `dbt` CLI를 호출하여
`models/staging/stg_orders.sql` 모델을 DuckDB에 빌드하고 결과를 조회합니다.
따라서 stg_orders.sql 파일을 수정하면 이 러너의 출력이 실제로 바뀝니다.
"""
import os
import subprocess
import sys

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DUCKDB_PATH = os.path.join(PROJECT_DIR, "week11.duckdb")


def run_dbt(args):
    """실제 dbt CLI를 프로젝트 디렉터리에서 실행하고 출력을 스트리밍한다."""
    cmd = ["dbt"] + args + ["--profiles-dir", PROJECT_DIR]
    print(f"\n$ {' '.join(cmd)} (cwd={PROJECT_DIR})\n")
    result = subprocess.run(cmd, cwd=PROJECT_DIR, capture_output=True, text=True)
    print(result.stdout)
    if result.returncode != 0:
        print(result.stderr, file=sys.stderr)
        raise SystemExit(f"dbt {' '.join(args)} 실패 (exit {result.returncode})")
    return result


def show_table(table):
    import duckdb
    con = duckdb.connect(DUCKDB_PATH, read_only=True)
    try:
        rows = con.execute(f"SELECT * FROM {table}").fetchall()
        cols = [d[0] for d in con.execute(f"SELECT * FROM {table} LIMIT 0").description]
        print(f"📊 {table} 조회 결과 ({len(rows)}행): 컬럼 = {cols}")
        for r in rows:
            print("  •", r)
    finally:
        con.close()


def main():
    print("=" * 75)
    print("🚀 [dbt Core Basics] 실제 dbt CLI로 staging.stg_orders 빌드")
    print("=" * 75)

    run_dbt(["seed", "--select", "raw_orders", "--full-refresh"])
    run_dbt(["run", "--select", "stg_orders"])
    show_table("stg_orders")

    print("\n🎉 Level 1 dbt Staging 실습 완료! (실제 dbt run 결과)")


if __name__ == "__main__":
    main()
