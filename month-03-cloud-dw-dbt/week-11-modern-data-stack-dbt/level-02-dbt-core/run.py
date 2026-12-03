#!/usr/bin/env python3
"""
Week 11 - Level 2: Intermediate & Mart 모델 파이프라인 러너 (REAL dbt CLI)

실제 `dbt` CLI로 stg_orders ➔ int_user_orders / fct_daily_sales 계보를 빌드합니다.
fct_daily_sales.sql 또는 int_user_orders.sql를 수정하면 출력이 실제로 반영됩니다.
"""
import os
import subprocess
import sys

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DUCKDB_PATH = os.path.join(PROJECT_DIR, "week11.duckdb")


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
        rows = con.execute(f"SELECT * FROM {table}").fetchall()
        cols = [d[0] for d in con.execute(f"SELECT * FROM {table} LIMIT 0").description]
        print(f"\n📊 {table} ({len(rows)}행): 컬럼 = {cols}")
        for r in rows:
            print("  •", r)
    finally:
        con.close()


def main():
    print("=" * 75)
    print("🚀 [dbt Models & Marts] stg_orders ➔ int_user_orders & fct_daily_sales")
    print("=" * 75)

    run_dbt(["seed", "--select", "raw_orders", "--full-refresh"])
    run_dbt(["run", "--select", "stg_orders", "int_user_orders", "fct_daily_sales"])

    show_table("fct_daily_sales")
    show_table("int_user_orders")

    print("\n🎉 Level 2 dbt Core 모델링 실습 완료! (실제 dbt run 결과)")


if __name__ == "__main__":
    main()
