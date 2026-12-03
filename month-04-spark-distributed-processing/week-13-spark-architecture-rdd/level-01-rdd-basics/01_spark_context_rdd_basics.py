#!/usr/bin/env python3
"""
Week 13 - Level 1 - 실습 01: SparkContext & RDD 저수준 분산 연산 (실제 PySpark)

실제 SparkSession(local[*])을 띄워 SparkContext.parallelize()로 RDD를 생성하고,
파티션 분산 / map / filter / collect 및 지연 평가(Lazy Evaluation)를 직접 확인합니다.
"""
from pyspark.sql import SparkSession


def build_spark(app_name: str) -> SparkSession:
    """local[*] 모드의 실제 Spark 세션 생성 (Docker/클러스터 불필요)."""
    spark = (
        SparkSession.builder
        .master("local[*]")
        .appName(app_name)
        .config("spark.ui.enabled", "false")
        .config("spark.sql.shuffle.partitions", "8")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")
    return spark


def main():
    print("=" * 70)
    print("🚀 [Spark RDD Basics] 실제 SparkContext 분산 파티셔닝 & Transformation")
    print("=" * 70)

    spark = build_spark("week13-l1-rdd-basics")
    sc = spark.sparkContext

    # 1) parallelize 로 4개 파티션에 데이터 분산
    raw_numbers = list(range(1, 11))
    rdd = sc.parallelize(raw_numbers, numSlices=4)
    print(f"📦 [Partitions] 요청 파티션 수: 4, 실제 getNumPartitions() = {rdd.getNumPartitions()}")
    print(f"📦 [glom] 파티션별 실제 데이터 분산: {rdd.glom().collect()}")

    # 2) Lazy Transformation 체이닝: (x * 10) 후 (x > 30) 필터
    transformed_rdd = rdd.map(lambda x: x * 10).filter(lambda x: x > 30)
    print("⏳ map()/filter()는 지연 평가(Lazy)되어 아직 실제 연산이 일어나지 않았습니다.")
    print(f"⏳ [Lineage] toDebugString:\n{transformed_rdd.toDebugString().decode()}")

    # 3) Action 트리거 → 실제 분산 실행
    collected = transformed_rdd.collect()
    print(f"⚡ [Action: collect()] 최종 연산 결과: {collected}")

    # 4) 실제 결과 검증 (학습자가 코드를 깨뜨리면 즉시 감지)
    expected = [x * 10 for x in raw_numbers if x * 10 > 30]
    assert collected == expected, f"결과 불일치: {collected} != {expected}"
    assert rdd.getNumPartitions() == 4, "파티션 수가 4가 아닙니다"
    print("✅ [Assert] 분산 연산 결과가 기대값과 정확히 일치합니다.")

    print("\n🎉 Level 1 - 01 실습 완료!")


if __name__ == "__main__":
    main()
