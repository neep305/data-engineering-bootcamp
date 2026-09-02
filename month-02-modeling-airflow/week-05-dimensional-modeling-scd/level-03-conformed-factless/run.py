#!/usr/bin/env python3
"""
Week 05 - Level 3: Conformed Dimension & Factless Fact 모델링 실행 러너
"""
import sqlite3
import os

def run_level3():
    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()
    script_dir = os.path.dirname(__file__)

    files = [
        ("01_conformed_dimension_bus.sql", "실습 01: Conformed Dimension & Bus Matrix"),
        ("02_factless_fact_coverage.sql", "실습 02: Factless Fact 프로모션 커버리지"),
        ("03_accumulating_snapshot.sql", "실습 03: Accumulating Snapshot 리드타임 측정")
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
    print("🎉 Week 05 - Level 3 고급 팩트 모델링 실습 완료!")

if __name__ == "__main__":
    run_level3()
