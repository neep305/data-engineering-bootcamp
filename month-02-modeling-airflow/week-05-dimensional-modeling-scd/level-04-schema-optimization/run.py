#!/usr/bin/env python3
"""
Week 05 - Level 4: 스키마 정규화 vs 비정규화 최적화 실행 러너
"""
import sqlite3
import os

def run_level4():
    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()
    script_dir = os.path.dirname(__file__)

    files = [
        ("01_snowflake_normalization.sql", "실습 01: 스노우플레이크 정규화 스키마"),
        ("02_wide_denormalized_mart.sql", "실습 02: 비정규화 와이드 마트 (OBT)"),
        ("03_benchmarking_queries.sql", "실습 03: 실행 계획 및 쿼리 플랜 비교")
    ]

    for filename, title in files:
        print("=" * 80)
        print(f"📄 [{title}] - {filename}")
        print("=" * 80)
        with open(os.path.join(script_dir, filename), "r", encoding="utf-8") as f:
            sql = f.read()
        
        for stmt in [s.strip() for s in sql.split(";") if s.strip()]:
            cur.execute(stmt)
            if cur.description:
                cols = [desc[0] for desc in cur.description]
                rows = cur.fetchall()
                header = " | ".join(f"{c:<20}" for c in cols)
                print(header)
                print("-" * len(header))
                for row in rows:
                    print(" | ".join(f"{str(v):<20}" for v in row))
                print()
        conn.commit()
    
    conn.close()
    print("🎉 Week 05 - Level 4 스키마 최적화 실습 완료!")

if __name__ == "__main__":
    run_level4()
