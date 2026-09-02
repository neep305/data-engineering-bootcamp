#!/usr/bin/env python3
"""
Week 10 - Level 1: Cloud DW 파티셔닝 & 클러스터링 실행 러너
"""
import sqlite3
import os

def main():
    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()
    script_dir = os.path.dirname(__file__)

    for fn, title in [("01_partition_clustering_ddl.sql", "DDL 및 파티션 생성"), ("02_partition_pruning_test.sql", "Partition Pruning 검증")]:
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
    print("🎉 Week 10 - Level 1 실습 완료!")

if __name__ == "__main__":
    main()
