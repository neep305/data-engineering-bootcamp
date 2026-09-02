#!/usr/bin/env python3
"""
Week 05 - Level 2: SCD Type 1 & 2 변경 이력 모델링 실행 러너
"""
import sqlite3
import os

def run_level2():
    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()
    script_dir = os.path.dirname(__file__)

    files = [
        ("01_scd_type1_overwrite.sql", "실습 01: SCD Type 1 단순 덮어쓰기"),
        ("02_scd_type2_versioning.sql", "실습 02: SCD Type 2 버전/유효기간 관리"),
        ("03_point_in_time_analytics.sql", "실습 03: SCD Type 2 시점 스냅샷 정확한 조인")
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
                header = " | ".join(f"{c:<22}" for c in cols)
                print(header)
                print("-" * len(header))
                for row in rows:
                    print(" | ".join(f"{str(v):<22}" for v in row))
                print()
        conn.commit()
    
    conn.close()
    print("🎉 Week 05 - Level 2 SCD 관리 실습 완료!")

if __name__ == "__main__":
    run_level2()
