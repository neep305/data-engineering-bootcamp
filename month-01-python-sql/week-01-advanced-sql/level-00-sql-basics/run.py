#!/usr/bin/env python3
"""
Week 01 - Level 0: SQL 기초 선수 과정 실행 및 정답 검증 러너

메모리 SQLite에 00_seed_dummy_data.sql을 적재한 뒤 01~04 실습 SQL을 순서대로 실행하고,
각 쿼리의 결과가 기대값과 같은지 확인합니다. 쿼리를 직접 고쳐 본 뒤 다시 실행하면
어느 쿼리의 결과가 달라졌는지 바로 알 수 있습니다.
"""
import os
import sqlite3
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

# 파일별, 쿼리 순서별 기대 결과 (정렬 순서까지 비교합니다)
EXPECTED = {
    "01_select_where.sql": [
        [(1, "Minjun", "Seoul"), (2, "Seoyeon", "Busan"), (3, "Jiho", "Seoul"),
         (4, "Sua", "Incheon"), (5, "Woojin", None)],
        [(1, "Minjun"), (3, "Jiho")],
        [(12, "Keyboard", 80000), (11, "Mouse", 30000), (20, "Coffee Beans", 15000)],
        [(1005, 2, "2026-03-10", "COMPLETED"), (1006, 4, "2026-03-12", "COMPLETED"),
         (1007, 1, "2026-03-15", "COMPLETED"), (1008, 3, "2026-03-18", "COMPLETED")],
        [(5, "Woojin", None)],
        [(2, "Seoyeon"), (4, "Sua")],
        [("Laptop", 1200000), ("Keyboard", 80000), ("Mouse", 30000)],
    ],
    "02_aggregate_group_by.sql": [
        [(9, 4)],
        [("CANCELLED", 1), ("COMPLETED", 7), ("PENDING", 1)],
        [(1, 3, 5), (2, 2, 8), (3, 1, 1), (4, 1, 1)],
        [("Electronics", 3, 30000, 1200000, 436667), ("Grocery", 2, 8000, 15000, 11500)],
    ],
    "03_join_basics.sql": [
        [(1001, "Minjun", "Laptop", 1, 1200000, "COMPLETED"),
         (1002, "Minjun", "Mouse", 2, 60000, "COMPLETED"),
         (1003, "Seoyeon", "Coffee Beans", 3, 45000, "COMPLETED"),
         (1004, "Jiho", "Keyboard", 1, 80000, "CANCELLED"),
         (1005, "Seoyeon", "Green Tea", 5, 40000, "COMPLETED"),
         (1006, "Sua", "Mouse", 1, 30000, "COMPLETED"),
         (1007, "Minjun", "Coffee Beans", 2, 30000, "COMPLETED"),
         (1008, "Jiho", "Coffee Beans", 1, 15000, "COMPLETED"),
         (1009, "Sua", "Laptop", 1, 1200000, "PENDING")],
        [(5, "Woojin")],
        [(30, "Notebook", "Stationery")],
    ],
    "04_join_group_by_report.sql": [
        [(1, "Minjun", "VIP", 3, 1290000), (2, "Seoyeon", "Gold", 2, 85000),
         (4, "Sua", "Gold", 1, 30000), (3, "Jiho", "Silver", 1, 15000),
         (5, "Woojin", "Silver", 0, 0)],
        [("Electronics", 3, 4, 1290000), ("Grocery", 4, 11, 130000)],
        [("Seoul", 2, 1305000), ("Busan", 1, 85000)],
    ],
}


def normalize(value):
    """SQLite는 ROUND 결과를 실수로 돌려주므로 정수로 표현 가능한 실수는 정수로 맞춥니다."""
    if isinstance(value, float) and value.is_integer():
        return int(value)
    return value


def create_sample_database():
    conn = sqlite3.connect(":memory:")
    conn.execute("PRAGMA foreign_keys = ON")
    with open(os.path.join(SCRIPT_DIR, "00_seed_dummy_data.sql"), encoding="utf-8") as f:
        # SQLite는 DROP TABLE ... CASCADE를 지원하지 않으므로 해당 키워드만 제거합니다.
        conn.executescript(f.read().replace("CASCADE", ""))
    conn.commit()
    return conn


def split_statements(sql):
    """주석만 있는 조각은 건너뛰고, 세미콜론 기준으로 SQL 문을 나눕니다."""
    statements = []
    for chunk in sql.split(";"):
        code_lines = [line for line in chunk.splitlines() if line.strip() and not line.strip().startswith("--")]
        if code_lines:
            statements.append(chunk.strip())
    return statements


def run_query_file(conn, filename, title):
    print("=" * 70)
    print(f"📄 [{title}] - {filename}")
    print("=" * 70)
    with open(os.path.join(SCRIPT_DIR, filename), encoding="utf-8") as f:
        statements = split_statements(f.read())

    expected_results = EXPECTED[filename]
    if len(statements) != len(expected_results):
        print(f"❌ 쿼리 개수가 다릅니다: 기대 {len(expected_results)}개, 실제 {len(statements)}개\n")
        return False

    passed = True
    for idx, (stmt, expected) in enumerate(zip(statements, expected_results), 1):
        print(f"🔹 [Query #{idx}]")
        try:
            cur = conn.execute(stmt)
        except sqlite3.Error as exc:
            print(f"❌ SQL 오류: {exc}\n")
            passed = False
            continue
        cols = [desc[0] for desc in cur.description]
        rows = [tuple(normalize(v) for v in r) for r in cur.fetchall()]
        col_str = " | ".join(f"{c:<16}" for c in cols)
        print(col_str)
        print("-" * len(col_str))
        for r in rows:
            print(" | ".join(f"{str(v):<16}" for v in r))
        if rows == expected:
            print(f"✅ 총 {len(rows)}개 행, 기대 결과와 일치\n")
        else:
            passed = False
            print("❌ 기대 결과와 다릅니다.")
            print(f"   기대값: {expected}\n")
    return passed


def main():
    print("🚀 [Week 01 - Level 0: SQL 기초 선수 과정] 실습 검증 시작\n")
    conn = create_sample_database()
    try:
        results = [
            run_query_file(conn, "01_select_where.sql", "실습 01: SELECT / WHERE / ORDER BY / LIMIT"),
            run_query_file(conn, "02_aggregate_group_by.sql", "실습 02: 집계 함수 / GROUP BY / HAVING"),
            run_query_file(conn, "03_join_basics.sql", "실습 03: INNER JOIN / LEFT JOIN"),
            run_query_file(conn, "04_join_group_by_report.sql", "실습 04: JOIN + GROUP BY 미니 리포트"),
        ]
    finally:
        conn.close()

    print("ℹ️  SQLite 로컬 검증입니다. PostgreSQL 호환성 검증은 포함하지 않습니다.")
    if all(results):
        print("🎉 Level 0 모든 실습 검증 완료! 이제 Level 1(CTE & 윈도우 함수)로 넘어가세요.")
        return 0
    print("⚠️  일부 쿼리의 결과가 기대값과 다릅니다. 위의 ❌ 표시를 확인하세요.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
