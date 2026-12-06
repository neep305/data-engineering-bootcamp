#!/usr/bin/env python3
"""
Week 08 - Level 3 - 실습 01: 데이터 품질 규칙(Data Quality Assertions) 엔진

[Week 08 Level 3 과제 정답] 참조 무결성 룰: fact_daily_sales.user_sk 가 dim_user_scd2.user_sk 에 존재하는지 검증
"""
import sqlite3

def run_data_quality_checks(conn, target_table: str = "mart_daily_sales"):
    cur = conn.cursor()
    print("=" * 70)
    print(f"🛡️ [Data Quality Check] '{target_table}' 무결성 검증 시작")
    print("=" * 70)

    # 1. Null 값 검사
    cur.execute(f"SELECT COUNT(*) FROM {target_table} WHERE order_id IS NULL OR customer_id IS NULL")
    null_count = cur.fetchone()[0]
    assert null_count == 0, f"❌ [품질 실패] 필수 컬럼에 {null_count}건의 Null 발견!"
    print("  ✅ [PASS] 필수 식별자 Null 체크 통과 (0건)")

    # 2. 값의 유효 범위 검사 (금액 > 0)
    cur.execute(f"SELECT COUNT(*) FROM {target_table} WHERE amount <= 0")
    invalid_range_count = cur.fetchone()[0]
    assert invalid_range_count == 0, f"❌ [품질 실패] {invalid_range_count}건의 비정상 금액(<=0) 발견!"
    print("  ✅ [PASS] 결제 금액 범위 체크(>0) 통과")

    # 3. 중복 PK 검사
    cur.execute(f"SELECT order_id, COUNT(*) FROM {target_table} GROUP BY order_id HAVING COUNT(*) > 1")
    duplicate_rows = cur.fetchall()
    assert len(duplicate_rows) == 0, f"❌ [품질 실패] {len(duplicate_rows)}건의 중복 PK 발견!"
    print("  ✅ [PASS] Primary Key 유일성 검증 통과")

    print("\n🎉 모든 데이터 품질 게이트웨이를 성공적으로 통과했습니다!")

def check_referential_integrity(conn, fact_table: str = "fact_daily_sales",
                                dim_table: str = "dim_user_scd2", key: str = "user_sk"):
    """팩트의 외래키가 차원에 없는 고아(orphan) 레코드를 감지. NULL 키도 고아로 간주한다."""
    cur = conn.cursor()
    cur.execute(f"""
        SELECT COUNT(*)
        FROM {fact_table} f
        LEFT JOIN {dim_table} d ON f.{key} = d.{key}
        WHERE d.{key} IS NULL
    """)
    orphan_count = cur.fetchone()[0]
    assert orphan_count == 0, f"❌ [품질 실패] {fact_table}.{key} 중 {dim_table} 에 없는 고아 레코드 {orphan_count}건 발견!"
    print(f"  ✅ [PASS] 참조 무결성 검증 통과 ({fact_table}.{key} → {dim_table}.{key})")


def main():
    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()
    cur.execute("CREATE TABLE mart_daily_sales (order_id TEXT, customer_id TEXT, amount INT)")
    cur.execute("INSERT INTO mart_daily_sales VALUES ('ORD-1', 'C-1', 50000), ('ORD-2', 'C-2', 80000)")
    conn.commit()

    run_data_quality_checks(conn, "mart_daily_sales")

    # 참조 무결성 데모: 정상 → 통과, 고아 키 추가 → 차단
    cur.execute("CREATE TABLE dim_user_scd2 (user_sk INTEGER PRIMARY KEY, user_id TEXT, is_current INT)")
    cur.execute("INSERT INTO dim_user_scd2 VALUES (1, 'U-1', 1), (2, 'U-2', 1)")
    cur.execute("CREATE TABLE fact_daily_sales (order_id TEXT, user_sk INT, amount INT)")
    cur.execute("INSERT INTO fact_daily_sales VALUES ('ORD-1', 1, 50000), ('ORD-2', 2, 80000)")
    check_referential_integrity(conn)
    cur.execute("INSERT INTO fact_daily_sales VALUES ('ORD-3', 99, 12000)")
    try:
        check_referential_integrity(conn)
    except AssertionError as e:
        print(f"  🛑 고아 팩트 적재 차단: {e}")
    conn.close()
    print("🎉 Level 3 - 01 실습 완료!")

if __name__ == "__main__":
    main()
