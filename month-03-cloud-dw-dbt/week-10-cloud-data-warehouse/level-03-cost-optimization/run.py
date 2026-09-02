#!/usr/bin/env python3
"""
Week 10 - Level 3: DW 비용 최적화 쿼리 러너
"""
import sqlite3
import os

def main():
    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()
    script_dir = os.path.dirname(__file__)

    for fn, title in [("01_query_cost_anti_patterns.sql", "비용 안티패턴"), ("02_cost_optimized_query.sql", "최적화 쿼리")]:
        print("=" * 75)
        print(f"📄 [{title}] - {fn}")
        print("=" * 75)
        with open(os.path.join(script_dir, fn), "r", encoding="utf-8") as f:
            sql = f.read()
        for stmt in [s.strip() for s in sql.split(";") if s.strip()]:
            cur.execute(stmt)
            if cur.description:
                cols = [d[0] for d in cur.description]
                rows = cur.fetchall()
                print(" | ".join(f"{c:<20}" for c in cols))
                print("-" * 60)
                for r in rows:
                    print(" | ".join(f"{str(v):<20}" for v in r))
                print()
        conn.commit()
    conn.close()
    print("🎉 Week 10 - Level 3 실습 완료!")

if __name__ == "__main__":
    main()
