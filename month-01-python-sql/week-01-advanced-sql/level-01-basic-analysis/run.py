#!/usr/bin/env python3
"""
Week 01 - Level 1: PostgreSQL 표준 쿼리 실행 및 검증 러너
"""
import sqlite3
import os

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

def run_query_file(conn, filename, title):
    print("=" * 70)
    print(f"📄 [{title}] - {filename}")
    print("=" * 70)
    
    script_dir = os.path.dirname(__file__)
    file_path = os.path.join(script_dir, filename)
    with open(file_path, "r", encoding="utf-8") as f:
        sql = f.read()

    cur = conn.cursor()
    statements = [s.strip() for s in sql.split(";") if s.strip()]
    for idx, stmt in enumerate(statements, 1):
        if len(statements) > 1:
            print(f"🔹 [Query #{idx}]")
        cur.execute(stmt)
        if cur.description:
            cols = [desc[0] for desc in cur.description]
            rows = cur.fetchall()
            col_str = " | ".join(f"{c:<16}" for c in cols)
            print(col_str)
            print("-" * len(col_str))
            for r in rows:
                print(" | ".join(f"{str(v):<16}" for v in r))
            print(f"✅ 총 {len(rows)}개 행 반환 완료\n")

def main():
    print("🚀 [Week 01 - Level 1: 기본 분석 SQL (PostgreSQL 기준)] 실습 검증 시작\n")
    conn = create_sample_database()
    
    run_query_file(conn, "01_cte_modularization.sql", "실습 01: CTE 다단계 분석 모듈화")
    run_query_file(conn, "02_window_ranking_dedup.sql", "실습 02: 윈도우 순위 함수 및 중복 제거")
    run_query_file(conn, "03_lead_lag_running_total.sql", "실습 03: LEAD/LAG 전일 대비 증감 및 누적합")
    
    conn.close()
    print("🎉 Level 1 모든 실습 검증 완료!")

if __name__ == "__main__":
    main()
