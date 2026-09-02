#!/usr/bin/env python3
"""
Week 13 - Level 2 - 실습 03: Spark DAG Scheduler의 Stage 분기 시각화
"""
def visualize_spark_dag():
    print("=" * 75)
    print("🚀 [Spark DAG Scheduler] 셔플 경계(Shuffle Boundary)에 따른 Stage 분할")
    print("=" * 75)

    dag_flow = """
    [Stage 0: Data Ingestion & Map]
      (text_rdd) ➔ map() ➔ flatMap() ➔ (Narrow) ➔ mapToPair()
                                                        │ (Shuffle Write)
    ════════════════════════════════════════════════════╪════════════════════════
                                                        ▼ (Shuffle Read)
    [Stage 1: Aggregation & Reduce]
      (Pair RDD) ➔ reduceByKey() ➔ (Narrow) ➔ saveAsTextFile() [Action!]
    """
    print(dag_flow)
    print("💡 핵심: reduceByKey(), join(), groupBy()와 같은 Wide 연산자가 등장하는 순간")
    print("   Spark DAG 스케줄러는 새로운 Stage를 생성하고 셔플(Shuffle)을 준비합니다.")

def main():
    visualize_spark_dag()
    print("\n🎉 Level 2 - 03 실습 완료!")

if __name__ == "__main__":
    main()
