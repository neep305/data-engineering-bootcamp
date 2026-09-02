#!/usr/bin/env python3
"""
Week 10 - Level 4: Time Travel & Zero-Copy Cloning 러너
"""
import sqlite3
import os

def main():
    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()
    script_dir = os.path.dirname(__file__)

    for fn, title in [("01_time_travel_undrop.sql", "Time Travel 복구"), ("02_zero_copy_clone_testing.sql", "Zero-Copy Clone")]:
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
    print("🎉 Week 10 - Level 4 실습 완료!")

if __name__ == "__main__":
    main()
