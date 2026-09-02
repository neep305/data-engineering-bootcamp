#!/usr/bin/env python3
"""
Week 12 - Level 2: dbt Cloud Sales Mart 변환 파이프라인
"""
import sqlite3

def run_dbt_cloud_transform(conn):
    cur = conn.cursor()
    print("⚙️ [dbt Transform] stg_cloud_sales ➔ fct_cloud_revenue_daily 빌드...")

    cur.execute("""
        CREATE VIEW IF NOT EXISTS stg_cloud_sales AS
        SELECT 
            txn_id,
            user_id,
            country,
            CASE WHEN currency = 'KRW' THEN amount / 1350.0 ELSE amount END AS amount_usd,
            DATE(txn_timestamp) AS sale_date
        FROM stg_raw_transactions;
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS fct_cloud_revenue_daily AS
        SELECT 
            sale_date,
            country,
            COUNT(txn_id) AS total_transactions,
            ROUND(SUM(amount_usd), 2) AS total_revenue_usd,
            ROUND(AVG(amount_usd), 2) AS avg_ticket_usd
        FROM stg_cloud_sales
        GROUP BY sale_date, country;
    """)

    conn.commit()
    print("📊 [fct_cloud_revenue_daily] 데이터 마트 산출 결과:")
    for r in cur.execute("SELECT * FROM fct_cloud_revenue_daily"):
        print("  •", r)

def main():
    conn = sqlite3.connect(":memory:")
    # Staging 준비
    from importlib import import_module
    import sys, os
    sys.path.append(os.path.join(os.path.dirname(__file__), "../level-01-storage-ingest"))
    import_module("01_s3_to_staging_loader").load_s3_parquet_to_staging(conn)

    run_dbt_cloud_transform(conn)
    conn.close()
    print("\n🎉 Level 2 - 01 실습 완료!")

if __name__ == "__main__":
    main()
