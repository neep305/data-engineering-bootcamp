#!/usr/bin/env python3
"""
Week 14 - Level 2 - 실습 01: PySpark Window 함수 (Rank, DenseRank, Lead, Lag)
"""
import sqlite3

def demonstrate_pyspark_window_ranking():
    print("=" * 75)
    print("🚀 [PySpark Window Functions] 카테고리별 매출 순위 및 전일 대비 증감(Lag)")
    print("=" * 75)

    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE sales_records (
            category TEXT,
            product_name TEXT,
            sale_date TEXT,
            revenue INT
        );
    """)

    cur.executemany("INSERT INTO sales_records VALUES (?, ?, ?, ?)", [
        ("Electronics", "Laptop", "2026-08-01", 1200000),
        ("Electronics", "Smartphone", "2026-08-02", 900000),
        ("Electronics", "Tablet", "2026-08-03", 600000),
        ("Fashion", "Jacket", "2026-08-01", 150000),
        ("Fashion", "Shoes", "2026-08-02", 120000),
        ("Fashion", "Hat", "2026-08-03", 50000)
    ])

    # Window Spec: Window.partitionBy("category").orderBy(col("revenue").desc())
    query = """
        SELECT 
            category,
            product_name,
            revenue,
            ROW_NUMBER() OVER (PARTITION BY category ORDER BY revenue DESC) AS row_num,
            RANK() OVER (PARTITION BY category ORDER BY revenue DESC) AS rank,
            LAG(revenue, 1) OVER (PARTITION BY category ORDER BY sale_date ASC) AS prev_day_revenue
        FROM sales_records;
    """

    print("📊 [Window Query Result]:")
    print(f"{'Category':<15} | {'Product':<12} | {'Revenue':<10} | {'Row#':<5} | {'Rank':<5} | {'Prev Day':<10}")
    print("-" * 70)
    for r in cur.execute(query):
        prev = str(r[5]) if r[5] is not None else "NULL"
        print(f"{r[0]:<15} | {r[1]:<12} | {r[2]:<10} | {r[3]:<5} | {r[4]:<5} | {prev:<10}")

    conn.close()

def main():
    demonstrate_pyspark_window_ranking()
    print("\n🎉 Level 2 - 01 실습 완료!")

if __name__ == "__main__":
    main()
