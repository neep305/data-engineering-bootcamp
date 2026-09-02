#!/usr/bin/env python3
"""
Week 21 - Level 2 - 실습 03: 하이브리드 서빙 뷰 (Speed + Batch 통합 조회)
"""
import sqlite3
import os
import sys

def main():
    print("=" * 75)
    print("🚀 [Hybrid Serving View] Speed Layer(실시간) + Batch Layer(콜드) 병합 쿼리")
    print("=" * 75)

    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()

    # 모듈 로드
    sys.path.append(os.path.dirname(__file__))
    __import__("01_speed_layer_view").init_speed_layer_db(conn)
    __import__("02_batch_layer_compaction").init_batch_layer_db(conn)

    # 하이브리드 뷰 생성: Batch Layer + Speed Layer (UNION ALL)
    hybrid_query = """
        SELECT user_id, SUM(amount) AS total_today_revenue
        FROM (
            SELECT user_id, amount FROM batch_layer_master
            UNION ALL
            SELECT user_id, amount FROM speed_layer_realtime
        )
        GROUP BY user_id
        ORDER BY total_today_revenue DESC;
    """

    print("\n📊 [통합 하이브리드 사용자 일일 매출]:")
    print(f"{'User ID':<10} | {'Total Revenue (KRW)':<20}")
    print("-" * 35)
    for r in cur.execute(hybrid_query):
        print(f"{r[0]:<10} | {r[1]:<20,}")

    conn.close()
    print("\n🎉 Week 21 - Level 2 실습 완료!")

if __name__ == "__main__":
    main()
