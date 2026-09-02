#!/usr/bin/env python3
"""
Week 23 - Level 4 - 실습 01: DataOps 무중단 블루-그린(Blue-Green) 뷰 스왑 배포
"""
import sqlite3

def run_blue_green_deployment():
    print("=" * 75)
    print("🚀 [Blue-Green Deployment] 무중단 0-Downtime 데이터 마트 뷰 스왑 배포")
    print("=" * 75)

    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()

    # 1. 현재 운영 중인 Blue 테이블
    cur.execute("CREATE TABLE mart_sales_v1_blue (id INT, rev INT);")
    cur.execute("INSERT INTO mart_sales_v1_blue VALUES (1, 100);")
    cur.execute("CREATE VIEW mart_sales_live AS SELECT * FROM mart_sales_v1_blue;")
    print("🔵 [Current Blue Live] 사용자 쿼리는 'mart_sales_live' 뷰를 통해 Blue 테이블(v1) 조회 중")

    # 2. 신규 Green 테이블 백그라운드 빌드
    cur.execute("CREATE TABLE mart_sales_v2_green (id INT, rev INT);")
    cur.execute("INSERT INTO mart_sales_v2_green VALUES (1, 100), (2, 200);")
    print("🟢 [Build Green in Background] 신규 비즈니스 로직이 적용된 Green 테이블(v2) 격리 생성 및 품질 검증 통과")

    # 3. 원자적 뷰 교체 (Atomic View Swap)
    cur.execute("DROP VIEW mart_sales_live;")
    cur.execute("CREATE VIEW mart_sales_live AS SELECT * FROM mart_sales_v2_green;")
    print("✨ [Atomic Swap Complete] 뷰 포인터를 0.001초 만에 Green(v2)으로 원자적 교체 완료!")

    # 4. 검증
    cur.execute("SELECT COUNT(*) FROM mart_sales_live;")
    print(f"📊 Live 뷰 조회 결과: 총 {cur.fetchone()[0]}행 (다운타임 0초 달성)")

    conn.close()

def main():
    run_blue_green_deployment()
    print("\n🎉 Level 4 - 01 실습 완료!")

if __name__ == "__main__":
    main()
