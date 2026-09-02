#!/usr/bin/env python3
"""
Week 13 - Level 2 - 실습 01: Narrow vs Wide Dependency와 Stage 분기 원리
"""
def explain_dependencies():
    print("=" * 75)
    print("🚀 [Spark Execution DAG] Narrow vs Wide Dependency 비교")
    print("=" * 75)

    narrow_ops = ["map()", "flatMap()", "filter()", "union()"]
    wide_ops = ["groupByKey()", "reduceByKey()", "join()", "distinct()", "repartition()"]

    print("🟢 [1] Narrow Dependency (좁은 의존성):")
    print(f"  • 대표 연산: {', '.join(narrow_ops)}")
    print("  • 특징: 부모 RDD의 파티션이 자식 RDD의 최대 1개 파티션에만 매핑됨.")
    print("  • 장점: 네트워크 I/O 없이 동일 노드 메모리 상에서 Pipelining 처리 (초고속)")

    print("\n🔴 [2] Wide Dependency (넓은 의존성 - Shuffle 발생):")
    print(f"  • 대표 연산: {', '.join(wide_ops)}")
    print("  • 특징: 부모 RDD의 파티션 데이터가 자식 RDD의 여러 파티션으로 재분배(Shuffle)됨.")
    print("  • 단점: 디스크 I/O 발생, 네트워크 대역폭 소모, Stage 경계(Stage Boundary) 생성의 주원인!")

def main():
    explain_dependencies()
    print("\n🎉 Level 2 - 01 실습 완료!")

if __name__ == "__main__":
    main()
