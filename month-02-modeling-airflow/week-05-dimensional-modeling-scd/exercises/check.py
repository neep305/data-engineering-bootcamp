#!/usr/bin/env python3
"""
Week 05 실습 과제 자동 채점기 (Exercise Checker)

사용법 (week-05-dimensional-modeling-scd 폴더 기준):
  python3 exercises/check.py ex1                   # 내가 수정한 레슨 파일 채점
  python3 exercises/check.py ex2 --file my.sql     # 특정 SQL 파일 채점
  python3 exercises/check.py --all --solutions     # 정답 파일(solutions/)로 채점기 자체 검증 (CI 용)

각 레벨의 run.py 와 같은 순서로 앞선 SQL 파일을 먼저 실행한 뒤(인메모리 SQLite), 채점 대상 파일을 실행합니다.
SQLite 통과가 PostgreSQL 호환성까지 보장하지는 않습니다.
"""
import argparse
import os
import re
import sqlite3
import sys

WEEK_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOL_DIR = os.path.join(WEEK_DIR, "exercises", "solutions")

LEVEL_FILES = {
    "level-01-star-schema": ["01_dim_date.sql", "02_dim_user_product.sql", "03_fact_sales_transaction.sql"],
    "level-02-scd-management": ["01_scd_type1_overwrite.sql", "02_scd_type2_versioning.sql", "03_point_in_time_analytics.sql"],
    "level-03-conformed-factless": ["01_conformed_dimension_bus.sql", "02_factless_fact_coverage.sql", "03_accumulating_snapshot.sql"],
    "level-04-schema-optimization": ["01_snowflake_normalization.sql", "02_wide_denormalized_mart.sql", "03_benchmarking_queries.sql"],
}


class CheckFailed(AssertionError):
    pass


def expect(cond, msg):
    if not cond:
        raise CheckFailed(msg)


def execute(conn, path):
    expect(os.path.exists(path), f"파일을 찾을 수 없습니다: {path}")
    sql = open(path, encoding="utf-8").read()
    results = []
    for stmt in [s.strip() for s in sql.split(";") if s.strip()]:
        body = "\n".join(l for l in stmt.splitlines() if not l.strip().startswith("--")).strip()
        if not body:
            continue
        try:
            cur = conn.execute(body)
        except sqlite3.Error as e:
            raise CheckFailed(f"SQL 실행 오류: {e}\n--- 구문 ---\n{body[:300]}")
        if cur.description:
            results.append(([d[0].lower() for d in cur.description], cur.fetchall(), body))
    conn.commit()
    return results


def run_level(level, target_name, target_path):
    """레벨의 SQL 파일을 순서대로 실행하되 target_name 파일은 target_path 로 대체합니다."""
    conn = sqlite3.connect(":memory:")
    for name in LEVEL_FILES[level]:
        path = target_path if name == target_name else os.path.join(WEEK_DIR, level, name)
        res = execute(conn, path)
        if name == target_name:
            return conn, res
    raise RuntimeError(target_name)


def approx(a, b, tol=1e-6):
    return a is not None and b is not None and abs(float(a) - float(b)) <= tol


# ------------------------------------------------------------------------------
# Level 1: 2026년 8월 주말 카테고리별 총 매출
# ------------------------------------------------------------------------------
def check_ex1(path):
    conn, results = run_level("level-01-star-schema", "03_fact_sales_transaction.sql", path)
    expected = dict(conn.execute("""
        SELECT p.category_l1, SUM(f.sales_amount) FROM fact_sales f
        JOIN dim_date d ON f.date_id = d.date_id JOIN dim_product p ON f.product_sk = p.product_sk
        WHERE d.year = 2026 AND d.month = 8 AND d.is_weekend = 1 GROUP BY p.category_l1""").fetchall())
    expect(expected, "fact_sales 에 2026년 8월 주말 매출이 없습니다. 시드 데이터를 지우지 않았는지 확인하세요.")
    for cols, rows, _ in results:
        if len(rows) != len(expected) or len(cols) < 2:
            continue
        # 카테고리 컬럼과 합계 컬럼을 값으로 찾아 비교
        got = {}
        for row in rows:
            cat = next((v for v in row if v in expected), None)
            nums = [v for v in row if isinstance(v, (int, float)) and not isinstance(v, bool)]
            if cat is not None and nums:
                got[cat] = nums[-1]
        if set(got) == set(expected) and all(approx(got[k], expected[k]) for k in expected):
            return "2026년 8월 주말 카테고리별 매출 일치: " + ", ".join(f"{k}={v:,.0f}" for k, v in sorted(expected.items()))
    raise CheckFailed("2026년 8월 주말(is_weekend = 1) 카테고리별 총 매출 결과가 없습니다.\n"
                      f"  기대값: {expected}\n  힌트: dim_date 와 dim_product 를 조인하고 category_l1 로 GROUP BY 하세요.")


# ------------------------------------------------------------------------------
# Level 2: CUST_102 SCD Type 2 이력 추가 + 현재 유효 레코드 필터
# ------------------------------------------------------------------------------
def check_ex2(path):
    conn, results = run_level("level-02-scd-management", "02_scd_type2_versioning.sql", path)
    rows = conn.execute("""SELECT customer_id, city, effective_from, effective_to, is_current
                           FROM dim_customer_scd2 ORDER BY customer_id, effective_from""").fetchall()
    for cid in ("CUST_101", "CUST_102"):
        hist = [r for r in rows if r[0] == cid]
        expect(hist, f"{cid} 이력이 dim_customer_scd2 에 없습니다.")
        expect(sum(r[4] for r in hist) == 1, f"{cid} 의 is_current = 1 레코드는 정확히 1개여야 합니다.")
        expect(hist[-1][4] == 1 and hist[-1][3] == "9999-12-31",
               f"{cid} 의 최신 버전은 is_current = 1, effective_to = '9999-12-31' 이어야 합니다.")
        for prev, nxt in zip(hist, hist[1:]):
            expect(prev[4] == 0, f"{cid} 의 과거 버전({prev[2]})은 is_current = 0 으로 만료되어야 합니다.")
            expect(prev[3] < nxt[2], f"{cid} 의 유효기간이 겹칩니다: {prev[2]}~{prev[3]} / {nxt[2]}~")
    c102 = [r for r in rows if r[0] == "CUST_102"]
    expect(len(c102) >= 2, "CUST_102 는 가입(최초 버전)과 주소 변경 이력으로 최소 2개 버전이 필요합니다.")
    expect(len({r[1] for r in c102}) >= 2, "CUST_102 의 버전 사이에 주소(city) 변경이 있어야 합니다.")

    current_sets = [(c, r) for c, r, s in results if "is_current" in s.lower() and "customer_id" in c]
    expect(current_sets, "is_current = 1 로 필터링한 현재 유효 레코드 조회 SELECT 가 없습니다.")
    cols, cur_rows = current_sets[-1]
    ids = [r[cols.index("customer_id")] for r in cur_rows]
    expect(sorted(ids) == ["CUST_101", "CUST_102"],
           f"현재 유효 레코드 조회 결과는 고객당 1행(CUST_101, CUST_102)이어야 합니다. 결과: {ids}")
    if "is_current" in cols:
        expect(all(r[cols.index("is_current")] == 1 for r in cur_rows), "현재 유효 레코드만 반환해야 합니다.")
    return f"CUST_102 {len(c102)}개 버전 이력 + 현재 유효 레코드 2건(고객당 1건) 확인"


# ------------------------------------------------------------------------------
# Level 3: 결제 → 출고 평균 소요 일수
# ------------------------------------------------------------------------------
def check_ex3(path):
    conn, results = run_level("level-03-conformed-factless", "03_accumulating_snapshot.sql", path)
    expected = conn.execute("SELECT AVG(fulfillment_lag_days) FROM fact_order_fulfillment_snapshot").fetchone()[0]
    expect(expected is not None, "fulfillment_lag_days 가 계산된 주문이 없습니다.")
    for cols, rows, stmt in results:
        if "avg" in stmt.lower() and "fulfillment_lag_days" in stmt.lower() and len(rows) == 1:
            if any(approx(v, expected, tol=0.006) for v in rows[0] if isinstance(v, (int, float))):  # ROUND(.., 2) 허용
                n = conn.execute("SELECT COUNT(fulfillment_lag_days) FROM fact_order_fulfillment_snapshot").fetchone()[0]
                return f"평균 결제→출고 소요 일수 {float(expected):.2f}일 (출고 완료 주문 {n}건 기준)"
    raise CheckFailed(f"AVG(fulfillment_lag_days) 결과({float(expected):.2f})를 반환하는 SELECT 가 없습니다.")


# ------------------------------------------------------------------------------
# Level 4: 실행 계획 해석 (서술형, 키워드 자가 점검)
# ------------------------------------------------------------------------------
KEYWORDS = [
    (r"join|조인", "조인(JOIN) 횟수/비용"),
    (r"scan|스캔", "SCAN(전체 스캔) vs SEARCH(인덱스 탐색)"),
    (r"i/?o|페이지|블록|읽", "I/O(읽는 페이지/행 수)"),
    (r"snowflake|스노우플레이크|정규화", "스노우플레이크(정규화) 모델"),
    (r"obt|wide|와이드|비정규화", "OBT(와이드/비정규화) 모델"),
    (r"index|인덱스", "인덱스 유무의 영향"),
]


def check_ex4(path):
    conn, results = run_level("level-04-schema-optimization", "03_benchmarking_queries.sql",
                              os.path.join(WEEK_DIR, "level-04-schema-optimization", "03_benchmarking_queries.sql"))
    plans = [" / ".join(str(r[-1]) for r in rows) for cols, rows, s in results if s.upper().startswith("EXPLAIN")]
    expect(len(plans) == 2, "벤치마크 파일에서 실행 계획 2개를 얻지 못했습니다.")
    expect(os.path.exists(path), f"답안 파일을 찾을 수 없습니다: {path}")
    text = open(path, encoding="utf-8").read()
    body = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    body = "\n".join(l for l in body.splitlines() if not l.lstrip().startswith(">"))
    expect(len(re.sub(r"\s", "", body)) >= 200, "답안이 너무 짧습니다 (공백 제외 200자 이상 서술하세요).")
    missing = [label for pat, label in KEYWORDS if not re.search(pat, body, flags=re.I)]
    expect(not missing, "다음 관점이 답안에 빠져 있습니다: " + ", ".join(missing))
    return "실행 계획 확인 + 서술형 답안 키워드 자가 점검 통과 (정답 해설과 비교해 보세요)\n" + \
        "\n".join(f"     • 계획 {i + 1}: {p}" for i, p in enumerate(plans))


EXERCISES = {
    "ex1": (check_ex1, "level-01-star-schema/03_fact_sales_transaction.sql", "ex1_weekend_category_sales.sql"),
    "ex2": (check_ex2, "level-02-scd-management/02_scd_type2_versioning.sql", "ex2_scd_type2_cust_102.sql"),
    "ex3": (check_ex3, "level-03-conformed-factless/03_accumulating_snapshot.sql", "ex3_avg_fulfillment_lag.sql"),
    "ex4": (check_ex4, "exercises/work/ex4_explain_plan_answer.md", "ex4_explain_plan_answer.md"),
}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Week 05 실습 과제 채점기")
    ap.add_argument("exercise", nargs="?", choices=sorted(EXERCISES))
    ap.add_argument("--file", help="채점할 파일 경로 (기본: 과제가 지정한 레슨/작업 파일)")
    ap.add_argument("--all", action="store_true", help="모든 과제 채점")
    ap.add_argument("--solutions", action="store_true", help="solutions/ 정답 파일로 채점")
    args = ap.parse_args(argv)
    if not args.exercise and not args.all:
        ap.error("과제 번호(ex1~ex4) 또는 --all 을 지정하세요.")

    failed = 0
    for name in (sorted(EXERCISES) if args.all else [args.exercise]):
        fn, default_path, solution = EXERCISES[name]
        path = (os.path.abspath(args.file) if args.file else
                os.path.join(SOL_DIR, solution) if args.solutions else
                os.path.join(WEEK_DIR, default_path))
        try:
            print(f"✅ [{name}] PASS - {fn(path)}")
        except CheckFailed as e:
            failed += 1
            print(f"❌ [{name}] FAIL ({os.path.relpath(path, WEEK_DIR)})\n   {e}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
