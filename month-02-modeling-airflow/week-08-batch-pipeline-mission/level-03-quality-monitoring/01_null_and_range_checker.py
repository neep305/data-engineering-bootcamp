#!/usr/bin/env python3
"""
Week 08 - Level 3 - 실습 01: 데이터 품질 규칙(Data Quality Assertions) 엔진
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

def main():
    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()
    cur.execute("CREATE TABLE mart_daily_sales (order_id TEXT, customer_id TEXT, amount INT)")
    cur.execute("INSERT INTO mart_daily_sales VALUES ('ORD-1', 'C-1', 50000), ('ORD-2', 'C-2', 80000)")
    conn.commit()

    run_data_quality_checks(conn, "mart_daily_sales")
    conn.close()
    print("🎉 Level 3 - 01 실습 완료!")

if __name__ == "__main__":
    main()
