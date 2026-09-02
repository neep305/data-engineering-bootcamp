#!/usr/bin/env python3
"""
Week 01 - Level 4: PostgreSQL 표준 대용량 인덱스 튜닝 & 실행 계획 벤치마크 러너
"""
import sqlite3
import time
import os
import random
import re

def to_char(dt_val, fmt):
    if dt_val is None:
        return None
    dt_str = str(dt_val)
    if fmt == 'YYYY-MM':
        return dt_str[:7]
    return dt_str

def create_benchmark_database():
    print("⏳ [초기화] 50,000건의 대용량 주문 테이블 생성 중 (인메모리 DB)...")
    conn = sqlite3.connect(":memory:")
    conn.create_function("TO_CHAR", 2, to_char)
    conn.create_function("to_char", 2, to_char)
    
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE big_orders (
            order_id INTEGER PRIMARY KEY,
            user_id VARCHAR(30),
            amount INT,
            status VARCHAR(20),
            ordered_at TIMESTAMP
        );
    """)

    statuses = ['COMPLETED', 'PENDING', 'CANCELLED', 'REFUNDED']
    batch = []
    for i in range(1, 50001):
        uid = f"user_{random.randint(1, 2000)}"
        amt = random.randint(1000, 500000)
        st = random.choice(statuses)
        day = random.randint(1, 28)
        hour = random.randint(0, 23)
        dt = f"2026-08-{day:02d} {hour:02d}:00:00"
        batch.append((i, uid, amt, st, dt))

    cur.executemany("INSERT INTO big_orders VALUES (?, ?, ?, ?, ?)", batch)
    conn.commit()
    print("✅ 50,000건 데이터 생성 완료!\n")
    return conn

def execute_pg_compat(conn, sql):
    cur = conn.cursor()
    lines = [l for l in sql.splitlines() if not l.strip().startswith("--")]
    clean_sql = "\n".join(lines)
    
    # 1. EXPLAIN (ANALYZE, BUFFERS) -> EXPLAIN QUERY PLAN (SQLite 호환)
    t_sql = re.sub(r"EXPLAIN\s*\([^)]+\)", "EXPLAIN QUERY PLAN", clean_sql, flags=re.IGNORECASE)
    # 2. INCLUDE (...) 제거 (SQLite 호환)
    t_sql = re.sub(r"\s+INCLUDE\s*\([^)]+\)", "", t_sql, flags=re.IGNORECASE)
    
    statements = [s.strip() for s in t_sql.split(";") if s.strip()]
    for idx, stmt in enumerate(statements, 1):
        print(f"🔹 [Query #{idx}]: {stmt.splitlines()[0][:60]} ...")
        t0 = time.perf_counter()
        cur.execute(stmt)
        elapsed_ms = (time.perf_counter() - t0) * 1000

        if cur.description:
            cols = [desc[0] for desc in cur.description]
            rows = cur.fetchall()
            if "EXPLAIN" in stmt.upper():
                print(f"   [Execution Plan / Elapsed: {elapsed_ms:.2f}ms]")
                for r in rows:
                    print(f"   ➔ {r}")
            else:
                print(f"   [Result: {len(rows)} rows, Elapsed: {elapsed_ms:.2f}ms]")
                for r in rows[:3]:
                    print(f"   {r}")
                if len(rows) > 3:
                    print(f"   ... ({len(rows)-3} rows truncated)")
        else:
            print(f"   [DDL/DML Executed: {elapsed_ms:.2f}ms]")
        print("")
    conn.commit()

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
    print("🚀 [Week 01 - Level 4: 대용량 인덱스 & 실행 계획 튜닝 (PostgreSQL 기준)] 실습 검증 시작\n")
    conn = create_benchmark_database()
    run_query_file(conn, "01_explain_query_plan.sql", "실습 01: EXPLAIN 풀스캔 vs 인덱스 스캔 비교")
    run_query_file(conn, "02_composite_index_optimization.sql", "실습 02: 복합 인덱스 & 커버링 인덱스")
    run_query_file(conn, "03_anti_pattern_refactoring.sql", "실습 03: SQL 안티패턴 리팩토링 및 EXISTS")
    conn.close()
    print("🎉 Week 01 - Level 4 모든 실습 쿼리 검증 완료!")

if __name__ == "__main__":
    main()
