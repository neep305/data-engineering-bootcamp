#!/usr/bin/env python3
"""
Week 13 - Level 1 - 실습 02: RDD WordCount & Pair RDD reduceByKey (실제 PySpark)

분산 MapReduce의 고전인 WordCount 를 실제 RDD flatMap / map / reduceByKey 로 구현하고,
reduceByKey 가 유발하는 셔플과 map-side combine 을 확인합니다.
"""
from pyspark.sql import SparkSession


def build_spark(app_name: str) -> SparkSession:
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
    print("=" * 75)
    print("🚀 [RDD WordCount] 실제 분산 MapReduce (flatMap → map → reduceByKey)")
    print("=" * 75)

    spark = build_spark("week13-l1-wordcount")
    sc = spark.sparkContext

    corpus = [
        "Apache Spark is a unified analytics engine",
        "Spark distributed computing with Apache Spark RDD and DataFrame",
        "Spark provides high performance big data processing",
    ]
    lines = sc.parallelize(corpus, numSlices=3)

    # 1) FlatMap: 문장 → 소문자 단어 토큰 (Narrow)
    words = lines.flatMap(lambda line: line.lower().split())
    print(f"1️⃣ [FlatMap] 토큰 총 개수: {words.count()}개")

    # 2) Map: (word, 1) 페어 (Narrow)
    pairs = words.map(lambda w: (w, 1))

    # 3) ReduceByKey: 키별 합산 (Wide → Shuffle 발생)
    word_counts = pairs.reduceByKey(lambda a, b: a + b)
    print(f"2️⃣ [reduceByKey Lineage] (ShuffledRDD 확인):\n{word_counts.toDebugString().decode()}")

    result = dict(word_counts.collect())
    print("\n⚡ [ReduceByKey] 최종 단어별 빈도 집계:")
    for k, v in sorted(result.items(), key=lambda x: (-x[1], x[0])):
        print(f"  • {k:<15} : {v}회")

    # 4) 실제 결과 검증
    assert result["spark"] == 4, f"'spark' 카운트가 4가 아님: {result.get('spark')}"
    assert result["apache"] == 2, f"'apache' 카운트가 2가 아님: {result.get('apache')}"
    assert sum(result.values()) == words.count(), "합계가 전체 토큰 수와 불일치"
    print("✅ [Assert] WordCount 집계 결과가 기대값과 일치합니다.")

    print("\n🎉 Level 1 - 02 실습 완료!")


if __name__ == "__main__":
    main()
