#!/usr/bin/env python3
"""
Week 13 - Level 3 - 실습 02: Spark Physical Plan 해석 및 WholeStageCodegen 분석
"""
def explain_physical_plan_syntax():
    print("=" * 75)
    print("🚀 [Spark Physical Plan] `df.explain(extended=True)` 출력 해독 가이드")
    print("=" * 75)

    sample_plan = """
    == Physical Plan ==
    *(2) HashAggregate(keys=[user_id#10], functions=[sum(amount#12)])
    +- Exchange hashpartitioning(user_id#10, 200), ENSURE_REQUIREMENTS, [id=#45]
       +- *(1) HashAggregate(keys=[user_id#10], functions=[partial_sum(amount#12)])
          +- *(1) Project [user_id#10, amount#12]
             +- *(1) Filter (isnotnull(amount#12) AND (amount#12 > 0))
                +- *(1) FileScan parquet [user_id#10, amount#12, date#13] Batched: true, DataFilters: [isnotnull(amount#12), (amount#12 > 0)]
    """
    print(sample_plan)
    print("-" * 75)
    print("🔍 [실행 계획 핵심 기호 해석]:")
    print("  • *(1), *(2)      : Whole-Stage Java Bytecode Generation (JVM 바이트코드 컴파일로 CPU 캐시 최적화)")
    print("  • Exchange        : 네트워크 셔플(Shuffle) 발생 지점! (hashpartitioning)")
    print("  • HashAggregate   : Map단 부분 집계(partial_sum) 후 Reduce단 최종 집계(sum) 수행")
    print("  • FileScan parquet: Parquet 스토리지 엔진 레벨에서 필터링(DataFilters) 및 컬럼 프루닝 완료")

def main():
    explain_physical_plan_syntax()
    print("\n🎉 Level 3 - 02 실습 완료!")

if __name__ == "__main__":
    main()
