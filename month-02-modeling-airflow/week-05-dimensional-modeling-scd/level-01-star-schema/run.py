#!/usr/bin/env python3
"""
Week 05 - Level 1: Star Schema & Fact/Dimension 모델링 실행 러너
"""
import sqlite3
import os

def run_level1():
    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()
    script_dir = os.path.dirname(__file__)

    files = [
        ("01_dim_date.sql", "실습 01: Dim Date 차원 테이블"),
        ("02_dim_user_product.sql", "실습 02: Dim User & Dim Product 대리키 모델링"),
        ("03_fact_sales_transaction.sql", "실습 03: Fact Sales 스타 스키마 다차원 분석")
    ]

    for filename, title in files:
        print("=" * 75)
        print(f"📄 [{title}] - {filename}")
        print("=" * 75)
        with open(os.path.join(script_dir, filename), "r", encoding="utf-8") as f:
            sql = f.read()
        
        for stmt in [s.strip() for s in sql.split(";") if s.strip()]:
            cur.execute(stmt)
            if cur.description:
                cols = [desc[0] for desc in cur.description]
                rows = cur.fetchall()
                header = " | ".join(f"{c:<18}" for c in cols)
                print(header)
                print("-" * len(header))
                for row in rows:
                    print(" | ".join(f"{str(v):<18}" for v in row))
                print()
        conn.commit()
    
    conn.close()
    print("🎉 Week 05 - Level 1 스타 스키마 모델링 실습 완료!")

if __name__ == "__main__":
    run_level1()
