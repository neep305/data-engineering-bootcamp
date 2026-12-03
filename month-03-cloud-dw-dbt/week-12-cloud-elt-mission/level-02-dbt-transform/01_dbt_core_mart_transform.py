#!/usr/bin/env python3
"""
Week 12 - Level 2: dbt Cloud Sales Mart 변환 파이프라인 (REAL dbt CLI)

SQL을 재구현하지 않고 실제 `dbt` CLI로
models/staging/stg_cloud_sales.sql ➔ models/marts/fct_cloud_revenue_daily.sql를
DuckDB에 빌드합니다. stg_cloud_sales.sql(예: JPY 환산)을 수정하면 출력이 실제로 바뀝니다.
"""
import os
import subprocess
import sys

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
DUCKDB_PATH = os.path.join(PROJECT_DIR, "week12.duckdb")


def run_dbt(args):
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
        rows = con.execute(f"SELECT * FROM {table} ORDER BY 1, 2").fetchall()
        cols = [d[0] for d in con.execute(f"SELECT * FROM {table} LIMIT 0").description]
        print(f"\n📊 {table} ({len(rows)}행): 컬럼 = {cols}")
        for r in rows:
            print("  •", r)
    finally:
        con.close()


def run_dbt_cloud_transform():
    print("⚙️  [dbt Transform] stg_cloud_sales ➔ fct_cloud_revenue_daily 빌드")
    run_dbt(["seed", "--full-refresh"])
    run_dbt(["run"])
    show_table("fct_cloud_revenue_daily")


def main():
    print("=" * 70)
    print("🚀 [Week 12 - Level 2] 실제 dbt CLI Cloud Sales Mart 변환")
    print("=" * 70)
    run_dbt_cloud_transform()
    print("\n🎉 Level 2 - 01 실습 완료! (실제 dbt seed/run 결과)")


if __name__ == "__main__":
    main()
