#!/usr/bin/env python3
"""
Week 14 - Level 2 - 실습 02: 누적 매출 합계 (Running Total with rowsBetween)
"""
import sqlite3

def demonstrate_running_total():
    print("=" * 75)
    print("🚀 [Window Aggregate] rowsBetween을 활용한 일자별 누적 매출(Running Total)")
    print("=" * 75)

    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE daily_sales (
            sale_date DATE,
            daily_amount INT
        );
    """)
    cur.executemany("INSERT INTO daily_sales VALUES (?, ?)", [
        ("2026-08-01", 100000),
        ("2026-08-02", 150000),
        ("2026-08-03", 200000),
        ("2026-08-04", 120000),
        ("2026-08-05", 300000)
    ])

    # PySpark: Window.orderBy("sale_date").rowsBetween(Window.unboundedPreceding, Window.currentRow)
    query = """
        SELECT 
            sale_date,
            daily_amount,
            SUM(daily_amount) OVER (
                ORDER BY sale_date 
                ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
            ) AS running_cumulative_revenue,
            AVG(daily_amount) OVER (
                ORDER BY sale_date 
                ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
            ) AS moving_avg_3days
        FROM daily_sales;
    """

    print("📊 [Running Total & 3일 이동평균]:")
    print(f"{'Date':<12} | {'Daily Amount':<15} | {'Running Total':<18} | {'3-Day Moving Avg':<15}")
    print("-" * 70)
    for r in cur.execute(query):
        print(f"{r[0]:<12} | {r[1]:<15,} | {r[2]:<18,} | {r[3]:<15,.1f}")

    conn.close()

def main():
    demonstrate_running_total()
    print("\n🎉 Level 2 - 02 실습 완료!")

if __name__ == "__main__":
    main()
