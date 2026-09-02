#!/usr/bin/env python3
"""
Week 15 - Level 4 - 실습 02: Dynamic Partition Pruning (DPP)을 통한 팩트 파티션 스캔 생략
"""
def explain_dynamic_partition_pruning():
    print("=" * 75)
    print("🚀 [Dynamic Partition Pruning] 스타 스키마 조인 시 팩트 파티션 동적 스킵")
    print("=" * 75)

    scenario = """
    [Query]:
      SELECT f.sale_id, f.amount, d.country_name 
      FROM fact_daily_sales f
      JOIN dim_date d ON f.date_id = d.date_id
      WHERE d.quarter = 'Q3';
    """
    print(scenario)
    print("-" * 75)
    print("🔍 DPP 동작 원리:")
    print("  1. 차원 테이블(dim_date)의 필터 `quarter = 'Q3'`를 먼저 수행하여 해당하는 date_id 목록(예: 20260701~20260930) 추출")
    print("  2. 이 date_id 리스트를 Hashed Set(또는 Bloom Filter)으로 만들어 팩트 테이블(fact_daily_sales) 스캔 파이프라인에 브로드캐스트")
    print("  3. 팩트 테이블 스토리지 엔진은 Q1, Q2, Q4 파티션 파일을 아예 열어보지도 않고 **90일 치 파티션만 직접 스캔**")
    print("  ⚡ [효과]: 팩트 테이블 I/O 75% 절감!")

def main():
    explain_dynamic_partition_pruning()
    print("\n🎉 Level 4 - 02 실습 완료!")

if __name__ == "__main__":
    main()
