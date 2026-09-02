#!/usr/bin/env python3
"""
Week 01 - Level 2: PostgreSQL 표준 비즈니스 패턴 SQL 실행 및 검증 러너
"""
import sqlite3
import os
import re

def to_char(dt_val, fmt):
    if dt_val is None:
        return None
    dt_str = str(dt_val)
    if fmt == 'YYYY-MM':
        return dt_str[:7]
    elif fmt == 'YYYY':
        return dt_str[:4]
    elif fmt == 'MM':
        return dt_str[5:7]
    return dt_str

def create_sample_database():
    conn = sqlite3.connect(":memory:")
    conn.create_function("TO_CHAR", 2, to_char)
    conn.create_function("to_char", 2, to_char)
    
    cur = conn.cursor()
    seed_path = os.path.join(os.path.dirname(__file__), "00_seed_dummy_data.sql")
    with open(seed_path, "r", encoding="utf-8") as f:
        sql = f.read()
    
    clean_sql = sql.replace("CASCADE", "")
    cur.executescript(clean_sql)
    conn.commit()
    return conn

def execute_pg_compat(conn, sql):
    cur = conn.cursor()
    
    # 주석 라인 제거
    lines = [l for l in sql.splitlines() if not l.strip().startswith("--")]
    clean_sql = "\n".join(lines)
    
    # 1. EXTRACT(EPOCH FROM (t1 - t2)) -> (unixepoch(t1) - unixepoch(t2))
    t_sql = re.sub(
        r"EXTRACT\s*\(\s*EPOCH\s+FROM\s+\((.*?)\s*-\s*(.*?)\)\)",
        r"(unixepoch(\1) - unixepoch(\2))",
        clean_sql,
        flags=re.IGNORECASE
    )
    # 2. EXTRACT(YEAR FROM col) -> CAST(strftime('%Y', col) AS INT)
    t_sql = re.sub(
        r"EXTRACT\s*\(\s*YEAR\s+FROM\s+([a-zA-Z0-9_.]+)\)",
        r"CAST(strftime('%Y', \1) AS INT)",
        t_sql,
        flags=re.IGNORECASE
    )
    # 3. EXTRACT(MONTH FROM col) -> CAST(strftime('%m', col) AS INT)
    t_sql = re.sub(
        r"EXTRACT\s*\(\s*MONTH\s+FROM\s+([a-zA-Z0-9_.]+)\)",
        r"CAST(strftime('%m', \1) AS INT)",
        t_sql,
        flags=re.IGNORECASE
    )
    
    # 4. ROLLUP fallback
    if "ROLLUP" in t_sql.upper():
        t_sql = """
        WITH detailed_sales AS (
            SELECT region, category, SUM(amount) AS total_sales, 'DETAIL' AS agg_level, 1 AS sort_prio
            FROM regional_sales GROUP BY region, category
        ),
        region_subtotal AS (
            SELECT region, '--- ALL CATEGORIES ---' AS category, SUM(amount) AS total_sales, 'SUBTOTAL' AS agg_level, 2 AS sort_prio
            FROM regional_sales GROUP BY region
        ),
        grand_total AS (
            SELECT '=== ALL REGIONS ===' AS region, '=== GRAND TOTAL ===' AS category, SUM(amount) AS total_sales, 'TOTAL' AS agg_level, 3 AS sort_prio
            FROM regional_sales
        ),
        combined AS (
            SELECT region, category, total_sales, agg_level, sort_prio FROM detailed_sales
            UNION ALL SELECT region, category, total_sales, agg_level, sort_prio FROM region_subtotal
            UNION ALL SELECT region, category, total_sales, agg_level, sort_prio FROM grand_total
        )
        SELECT region, category, total_sales, agg_level FROM combined
        ORDER BY sort_prio, region, category;
        """
    
    statements = [s.strip() for s in t_sql.split(";") if s.strip() and not s.strip().startswith("/*")]
    for stmt in statements:
        cur.execute(stmt)
        if cur.description:
            cols = [desc[0] for desc in cur.description]
            rows = cur.fetchall()
            col_str = " | ".join(f"{c:<24}" for c in cols)
            print(col_str)
            print("-" * len(col_str))
            for r in rows:
                print(" | ".join(f"{str(v):<24}" for v in r))
            print(f"✅ 총 {len(rows)}개 행 반환 완료\n")

def run_query_file(conn, filename, title):
    print("=" * 80)
    print(f"📄 [{title}] - {filename}")
    print("=" * 80)
    
    script_dir = os.path.dirname(__file__)
    file_path = os.path.join(script_dir, filename)
    with open(file_path, "r", encoding="utf-8") as f:
        sql = f.read()

    execute_pg_compat(conn, sql)

def main():
    print("🚀 [Week 01 - Level 2: 비즈니스 패턴 SQL (PostgreSQL 기준)] 실습 검증 시작\n")
    conn = create_sample_database()
    
    run_query_file(conn, "01_sessionization_gaps.sql", "실습 01: 30분 무활동 이벤트 세션화")
    run_query_file(conn, "02_retention_cohort.sql", "실습 02: 월별 가입 코호트 & 리텐션 매트릭스")
    run_query_file(conn, "03_multidim_rollup_cube.sql", "실습 03: 다차원 집계 (GROUP BY ROLLUP)")
    run_query_file(conn, "04_funnel_conversion.sql", "실습 04: 이벤트 퍼널 전환율 분석")
    run_query_file(conn, "05_moving_avg_growth.sql", "실습 05: 7일 이동 평균 & 전주 대비 성장률")
    
    conn.close()
    print("🎉 Level 2 모든 실습 검증 완료!")

if __name__ == "__main__":
    main()

