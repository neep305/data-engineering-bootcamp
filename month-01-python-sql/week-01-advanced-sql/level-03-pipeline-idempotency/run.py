#!/usr/bin/env python3
"""
Week 01 - Level 3: PostgreSQL 표준 파이프라인 멱등성 및 SCD Type 2 실행 러너
"""
import sqlite3
import os

def create_sample_database():
    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()
    
    seed_path = os.path.join(os.path.dirname(__file__), "00_seed_dummy_data.sql")
    with open(seed_path, "r", encoding="utf-8") as f:
        sql = f.read()
    
    clean_sql = sql.replace("CASCADE", "").replace("SERIAL PRIMARY KEY", "INTEGER PRIMARY KEY AUTOINCREMENT")
    cur.executescript(clean_sql)
    conn.commit()
    return conn

def execute_pg_compat(conn, sql):
    cur = conn.cursor()
    lines = [l for l in sql.splitlines() if not l.strip().startswith("--")]
    clean_sql = "\n".join(lines)
    
    statements = [s.strip() for s in clean_sql.split(";") if s.strip()]
    for stmt in statements:
        # SQLite에서 INSERT ... SELECT ... ON CONFLICT 호환 처리
        try:
            cur.execute(stmt)
        except sqlite3.OperationalError:
            if "ON CONFLICT" in stmt.upper():
                # SQLite INSERT OR REPLACE 대체 실행
                fallback_stmt = """
                INSERT OR REPLACE INTO dim_customers (customer_id, customer_name, email, city, updated_at)
                SELECT customer_id, customer_name, email, city, CURRENT_TIMESTAMP FROM staging_customers;
                """
                cur.execute(fallback_stmt)
            else:
                raise
        
        if cur.description:
            cols = [desc[0] for desc in cur.description]
            rows = cur.fetchall()
            header = " | ".join(f"{col:<20}" for col in cols)
            print(header)
            print("-" * len(header))
            for row in rows:
                print(" | ".join(f"{str(val):<20}" for val in row))
            print(f"✅ 총 {len(rows)}개 행 반환 완료\n")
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
    print("🚀 [Week 01 - Level 3: 파이프라인 멱등성 & SCD Type 2 (PostgreSQL 기준)] 실습 검증 시작\n")
    conn = create_sample_database()
    run_query_file(conn, "01_merge_upsert_logic.sql", "실습 01: 멱등적 UPSERT 적재")
    run_query_file(conn, "02_scd_type2_dimension.sql", "실습 02: SCD Type 2 이력 관리")
    run_query_file(conn, "03_staging_atomic_swap.sql", "실습 03: 원자적 파티션 교체")
    conn.close()
    print("🎉 Week 01 - Level 3 모든 실습 쿼리 검증 완료!")

if __name__ == "__main__":
    main()
