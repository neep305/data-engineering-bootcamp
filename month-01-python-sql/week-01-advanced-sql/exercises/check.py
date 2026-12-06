#!/usr/bin/env python3
"""
Week 01 실습 과제 자동 채점기 (Exercise Checker)

사용법 (week-01-advanced-sql 폴더 기준):
  python3 exercises/check.py ex1                  # 내가 수정한 레슨 파일 채점
  python3 exercises/check.py ex3 --file my.sql    # 특정 SQL 파일 채점
  python3 exercises/check.py --all --solutions    # 정답 파일(solutions/)로 채점기 자체 검증 (CI 용)

채점은 레슨 러너와 같은 인메모리 SQLite + PostgreSQL 호환 변환으로 수행합니다.
SQLite 통과가 PostgreSQL 호환성까지 보장하지는 않습니다.
"""
import argparse
import os
import re
import sqlite3
import sys

WEEK_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EX_DIR = os.path.join(WEEK_DIR, "exercises")
SOL_DIR = os.path.join(EX_DIR, "solutions")


class CheckFailed(AssertionError):
    pass


def expect(cond, msg):
    if not cond:
        raise CheckFailed(msg)


# ------------------------------------------------------------------------------
# SQL 실행 헬퍼 (레슨 run.py와 동일한 SQLite 호환 규칙)
# ------------------------------------------------------------------------------
def _to_char(dt_val, fmt):
    if dt_val is None:
        return None
    s = str(dt_val)
    return {"YYYY-MM": s[:7], "YYYY": s[:4], "MM": s[5:7]}.get(fmt, s)


def seeded_db(level_dir):
    conn = sqlite3.connect(":memory:")
    conn.create_function("TO_CHAR", 2, _to_char)
    with open(os.path.join(WEEK_DIR, level_dir, "00_seed_dummy_data.sql"), encoding="utf-8") as f:
        sql = f.read()
    sql = sql.replace("CASCADE", "").replace("SERIAL PRIMARY KEY", "INTEGER PRIMARY KEY AUTOINCREMENT")
    conn.executescript(sql)
    return conn


def pg_to_sqlite(sql):
    lines = [l for l in sql.splitlines() if not l.strip().startswith("--")]
    s = "\n".join(lines)
    s = re.sub(r"EXTRACT\s*\(\s*EPOCH\s+FROM\s+\((.*?)\s*-\s*(.*?)\)\)",
               r"(unixepoch(\1) - unixepoch(\2))", s, flags=re.IGNORECASE)
    s = re.sub(r"EXPLAIN\s*\([^)]+\)", "EXPLAIN QUERY PLAN", s, flags=re.IGNORECASE)
    return [st.strip() for st in s.split(";") if st.strip()]


def run_sql_file(conn, path):
    """파일의 모든 구문을 실행하고 SELECT 결과 집합 목록 [(columns, rows, stmt)]을 반환합니다."""
    expect(os.path.exists(path), f"파일을 찾을 수 없습니다: {path}")
    with open(path, encoding="utf-8") as f:
        statements = pg_to_sqlite(f.read())
    expect(statements, f"실행할 SQL 구문이 없습니다: {path}")
    results = []
    cur = conn.cursor()
    for stmt in statements:
        try:
            cur.execute(stmt)
        except sqlite3.Error as e:
            raise CheckFailed(f"SQL 실행 오류: {e}\n--- 구문 ---\n{stmt[:300]}")
        if cur.description:
            cols = [d[0].lower() for d in cur.description]
            results.append((cols, cur.fetchall(), stmt))
    conn.commit()
    return results


def result_sets_with(results, *columns):
    return [(c, r, s) for c, r, s in results if all(col in c for col in columns)]


# ------------------------------------------------------------------------------
# Exercise 1 - Level 1: 카테고리별 매출 Top-2
# ------------------------------------------------------------------------------
def check_ex1(path):
    conn = seeded_db("level-01-basic-analysis")
    products = conn.execute("SELECT category, product_name, sales_amount FROM products").fetchall()
    expected = set()
    for cat in {p[0] for p in products}:
        top = sorted([p for p in products if p[0] == cat], key=lambda p: (-p[2], p[1]))[:2]
        expected |= {(p[0], p[1]) for p in top}

    results = result_sets_with(run_sql_file(conn, path), "category", "product_name")
    expect(results, "category, product_name 컬럼을 반환하는 SELECT 결과가 없습니다.")
    for cols, rows, _ in results:
        ci, pi = cols.index("category"), cols.index("product_name")
        got = {(r[ci], r[pi]) for r in rows}
        if got == expected and len(rows) == len(expected):
            return f"카테고리별 Top-2 상품 {len(rows)}건 일치"
    raise CheckFailed(
        "카테고리별 매출 상위 2개 상품만 반환해야 합니다.\n"
        f"  기대값: {sorted(expected)}\n"
        f"  힌트: 순위 컬럼을 CTE/서브쿼리로 감싼 뒤 WHERE ranking <= 2 로 필터링하세요.")


# ------------------------------------------------------------------------------
# Exercise 2 - Level 2: 세션 무활동 기준 10분(600초) 실험
# ------------------------------------------------------------------------------
def _count_sessions(events, threshold_sec):
    from datetime import datetime
    sessions = 0
    by_user = {}
    for uid, t in events:
        by_user.setdefault(uid, []).append(datetime.fromisoformat(t))
    for times in by_user.values():
        times.sort()
        prev = None
        for t in times:
            if prev is None or (t - prev).total_seconds() >= threshold_sec:
                sessions += 1
            prev = t
    return sessions


def check_ex2(path):
    conn = seeded_db("level-02-business-patterns")
    events = conn.execute("SELECT user_id, event_time FROM user_web_events").fetchall()
    exp_600, exp_1800 = _count_sessions(events, 600), _count_sessions(events, 1800)

    results = result_sets_with(run_sql_file(conn, path), "session_id")
    expect(results, "session_id 컬럼을 반환하는 SELECT 결과가 없습니다.")
    cols, rows, _ = results[-1]
    got = len(rows)
    expect(got != exp_1800 or exp_1800 == exp_600,
           f"세션 수가 {got}개로 30분 기준 결과와 같습니다. 임계값을 1800 → 600 으로 바꿨는지 확인하세요.")
    expect(got == exp_600, f"10분(600초) 기준 기대 세션 수는 {exp_600}개인데 {got}개가 나왔습니다.")
    return f"세션 수 {exp_1800}개(30분) → {got}개(10분) 로 증가 확인"


# ------------------------------------------------------------------------------
# Exercise 3 - Level 3: 2026-06-01 시점 스냅샷 (Point-in-Time)
# ------------------------------------------------------------------------------
def check_ex3(path):
    conn = seeded_db("level-03-pipeline-idempotency")
    # 레슨 02 스크립트로 SCD2 이력을 먼저 만든 뒤 학습자 쿼리를 실행합니다.
    run_sql_file(conn, os.path.join(WEEK_DIR, "level-03-pipeline-idempotency", "02_scd_type2_dimension.sql"))
    expected = set(conn.execute(
        "SELECT user_id, tier, address FROM dim_user_scd2 "
        "WHERE '2026-06-01' BETWEEN start_date AND end_date").fetchall())

    results = result_sets_with(run_sql_file(conn, path), "user_id", "tier", "address")
    expect(results, "user_id, tier, address 컬럼을 반환하는 SELECT 결과가 없습니다.")
    cols, rows, _ = results[-1]
    got = {(r[cols.index("user_id")], r[cols.index("tier")], r[cols.index("address")]) for r in rows}
    expect(len(rows) == len(got) == len(expected) and got == expected,
           f"2026-06-01 시점 스냅샷이 다릅니다.\n  기대값: {sorted(expected)}\n  결과값: {sorted(got)}")
    return f"2026-06-01 시점 고객 {len(rows)}명의 등급/주소 일치 (이후 신규 가입·변경분 제외 확인)"


# ------------------------------------------------------------------------------
# Exercise 4 - Level 4: Sargable 리팩토링 실행 계획 비교 (SQLite 프록시)
# ------------------------------------------------------------------------------
def check_ex4(path):
    conn = sqlite3.connect(":memory:")
    conn.create_function("TO_CHAR", 2, _to_char)
    conn.execute("CREATE TABLE big_orders (order_id INTEGER PRIMARY KEY, user_id TEXT, "
                 "amount INT, status TEXT, ordered_at TIMESTAMP)")
    rows = [(i, f"user_{i % 2000}", 1000 + i, "COMPLETED",
             f"2026-{7 + i % 3:02d}-{1 + i % 28:02d} {i % 24:02d}:00:00") for i in range(1, 20001)]
    conn.executemany("INSERT INTO big_orders VALUES (?,?,?,?,?)", rows)
    conn.execute("CREATE INDEX idx_big_orders_ordered_at ON big_orders(ordered_at)")
    conn.execute("CREATE INDEX idx_big_orders_user_id ON big_orders(user_id)")

    results = run_sql_file(conn, path)
    plans = [(" ".join(str(r[-1]) for r in rows), stmt) for cols, rows, stmt in results
             if stmt.upper().startswith("EXPLAIN")]
    expect(len(plans) >= 2, "EXPLAIN 구문이 2개 이상(안티패턴/리팩토링) 있어야 합니다.")
    bad = [p for p, s in plans if "TO_CHAR" in s.upper()]
    good = [p for p, s in plans if "TO_CHAR" not in s.upper() and "ORDERED_AT" in s.upper()]
    # SQLite는 COUNT(*) 시 커버링 인덱스를 '전체 스캔(SCAN ... USING COVERING INDEX)'할 수 있으므로
    # 범위 탐색 여부는 SCAN(전체 순회) vs SEARCH(B-Tree 범위 탐색)로 구분합니다.
    expect(bad and all("SCAN" in p and "SEARCH" not in p for p in bad),
           "TO_CHAR(ordered_at, ...) 안티패턴 쿼리는 전체 스캔(SCAN)이어야 합니다.")
    expect(good and all("SEARCH" in p and "INDEX" in p for p in good),
           "리팩토링 쿼리는 ordered_at 범위 조건으로 인덱스(SEARCH ... USING INDEX)를 타야 합니다.")
    exists = [s for c, r, s in results if "EXISTS" in s.upper() and not s.upper().startswith("EXPLAIN")]
    expect(exists, "존재 여부 확인은 SELECT EXISTS(SELECT 1 ...) 형태로 작성해야 합니다.")

    bad_cnt = conn.execute("SELECT COUNT(*) FROM big_orders WHERE TO_CHAR(ordered_at,'YYYY-MM')='2026-08'").fetchone()[0]
    good_cnt = conn.execute("SELECT COUNT(*) FROM big_orders WHERE ordered_at >= '2026-08-01 00:00:00' "
                            "AND ordered_at < '2026-09-01 00:00:00'").fetchone()[0]
    expect(bad_cnt == good_cnt, "리팩토링 전/후 결과 건수가 달라졌습니다.")
    return f"안티패턴=Full SCAN, 리팩토링=Index SEARCH, 결과 건수 동일({good_cnt}건)"


EXERCISES = {
    "ex1": (check_ex1, "level-01-basic-analysis/02_window_ranking_dedup.sql", "ex1_top2_per_category.sql"),
    "ex2": (check_ex2, "level-02-business-patterns/01_sessionization_gaps.sql", "ex2_sessionization_10min.sql"),
    "ex3": (check_ex3, "exercises/work/ex3_point_in_time_snapshot.sql", "ex3_point_in_time_snapshot.sql"),
    "ex4": (check_ex4, "level-04-tuning-explain/03_anti_pattern_refactoring.sql", "ex4_sargable_refactor.sql"),
}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Week 01 실습 과제 채점기")
    ap.add_argument("exercise", nargs="?", choices=sorted(EXERCISES))
    ap.add_argument("--file", help="채점할 SQL 파일 경로 (기본: 과제가 지정한 레슨/작업 파일)")
    ap.add_argument("--all", action="store_true", help="모든 과제 채점")
    ap.add_argument("--solutions", action="store_true", help="solutions/ 정답 파일로 채점")
    args = ap.parse_args(argv)
    if not args.exercise and not args.all:
        ap.error("과제 번호(ex1~ex4) 또는 --all 을 지정하세요.")

    names = sorted(EXERCISES) if args.all else [args.exercise]
    failed = 0
    for name in names:
        fn, default_path, solution = EXERCISES[name]
        if args.file:
            path = os.path.abspath(args.file)
        elif args.solutions:
            path = os.path.join(SOL_DIR, solution)
        else:
            path = os.path.join(WEEK_DIR, default_path)
        try:
            msg = fn(path)
            print(f"✅ [{name}] PASS - {msg}")
        except CheckFailed as e:
            failed += 1
            print(f"❌ [{name}] FAIL ({os.path.relpath(path, WEEK_DIR)})\n   {e}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
