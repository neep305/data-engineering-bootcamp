#!/usr/bin/env python3
"""
Week 23 - Level 4 - 실습 02: 배포 장애 시 1초 즉시 롤백 엔진 (Instant Rollback)
"""
import sqlite3

def run_instant_rollback():
    print("=" * 75)
    print("🚀 [DataOps Instant Rollback] 배포 직후 이상 감지 시 1초 즉시 롤백")
    print("=" * 75)

    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()

    cur.execute("CREATE TABLE mart_sales_v1_blue (id INT);")
    cur.execute("CREATE TABLE mart_sales_v2_green_faulty (id INT);")
    
    # 뷰가 Green을 가리키고 있음
    cur.execute("CREATE VIEW mart_sales_live AS SELECT * FROM mart_sales_v2_green_faulty;")
    print("🚨 [Production Anomaly Detected] 신규 배포된 Green 테이블에서 데이터 누락 감지!")

    # 롤백 트리거 -> 뷰를 다시 Blue로 즉시 스왑
    cur.execute("DROP VIEW mart_sales_live;")
    cur.execute("CREATE VIEW mart_sales_live AS SELECT * FROM mart_sales_v1_blue;")
    print("🔄 [Rollback Complete] 1초 만에 안정된 이전 버전(Blue)으로 원복 완료!")

    conn.close()

def main():
    run_instant_rollback()
    print("\n🎉 Level 4 - 02 실습 완료!")

if __name__ == "__main__":
    main()
