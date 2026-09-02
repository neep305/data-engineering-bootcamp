#!/usr/bin/env python3
"""
Week 22 - Level 3 - 실습 02: Z-Order 다차원 클러스터링 기반 Data Skipping
"""
def explain_z_order_clustering():
    print("=" * 75)
    print("🚀 [Z-Order Clustering] OPTIMIZE table ZORDER BY (user_id, event_date)")
    print("=" * 75)

    explanation = """
    📌 일반 계층형 정렬(ORDER BY a, b):
      - 컬럼 a에 대해서는 완벽히 정렬되지만, 컬럼 b에 대해서는 정렬 효과가 급격히 상실됨.

    ✨ Z-Order 곡선(Z-Curve) 클러스터링:
      - 2개 이상의 컬럼 비트를 지그재그(Z) 형태로 인터리빙(Interleaving)하여 정렬.
      - WHERE user_id = 'U1' 조건과 WHERE event_date = '2026-08-30' 조건 모두에 대해
        동일하게 높은 통계 기반 Parquet File Skipping(90% 이상)을 제공!
    """
    print(explanation)
    print("-" * 75)
    print("💡 권장 사용: 자주 필터링되지만 카디널리티가 너무 높아 디렉터리 파티셔닝하기 어려운 2~4개 핵심 컬럼에 적용")

def main():
    explain_z_order_clustering()
    print("\n🎉 Level 3 - 02 실습 완료!")

if __name__ == "__main__":
    main()
