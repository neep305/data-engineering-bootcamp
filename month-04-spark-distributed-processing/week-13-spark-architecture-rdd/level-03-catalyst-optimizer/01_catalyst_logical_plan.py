#!/usr/bin/env python3
"""
Week 13 - Level 3 - 실습 01: Catalyst Optimizer의 논리적 실행 계획(Logical Plan) 최적화 4단계
"""
def trace_catalyst_pipeline():
    print("=" * 75)
    print("🚀 [Catalyst Optimizer] DataFrame 쿼리가 최적화되는 4단계 파이프라인")
    print("=" * 75)

    stages = [
        ("1. Unresolved Logical Plan", "SQL/DataFrame API 파싱 (컬럼명/테이블명의 실존 여부 미확인 상태)"),
        ("2. Analyzed Logical Plan", "Catalog(메타스토어)와 대조하여 실제 데이터 타입 및 컬럼 존재 여부 검증"),
        ("3. Optimized Logical Plan", "규칙 기반(Rule-based) 최적화 적용: Predicate Pushdown(필터 하강), Column Pruning(컬럼 가지치기)"),
        ("4. Physical Plans & Cost Model", "여러 물리적 실행 계획(BroadcastJoin vs SortMergeJoin)을 수립하고 비용 모델 기반 최적 계획 선정")
    ]

    for title, desc in stages:
        print(f"⚙️ {title:<30} ➔ {desc}")

    print("\n💡 Predicate Pushdown 예시:")
    print("   작성 코드: df.join(dim, 'id').filter(df.amount > 1000)")
    print("   Catalyst : df.filter(amount > 1000).join(dim, 'id') ➔ 조인 전에 필터링하여 셔플 데이터양 극적 절감!")

def main():
    trace_catalyst_pipeline()
    print("\n🎉 Level 3 - 01 실습 완료!")

if __name__ == "__main__":
    main()
