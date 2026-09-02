#!/usr/bin/env python3
"""
Week 13 - Level 1 - 실습 02: RDD WordCount 및 Key-Value 페어 연산 (reduceByKey)
"""
from collections import defaultdict

def simulate_rdd_wordcount(text_corpus: list):
    print("=" * 75)
    print("🚀 [RDD WordCount] 분산 MapReduce의 고전 WordCount 구현")
    print("=" * 75)

    # 1. FlatMap: 문장 ➔ 단어 분할
    words = [w.lower() for line in text_corpus for w in line.split()]
    print(f"1️⃣ [FlatMap] 토큰화된 단어 목록 ({len(words)}개): {words}")

    # 2. MapToPair: (단어, 1) 페어로 매핑
    pairs = [(w, 1) for w in words]
    print(f"2️⃣ [Map] (Key, 1) 쌍 생성: {pairs[:5]} ...")

    # 3. ReduceByKey: 키별 카운트 합산
    word_counts = defaultdict(int)
    for k, v in pairs:
        word_counts[k] += v

    print("\n⚡ [ReduceByKey] 최종 단어별 빈도 집계:")
    for k, v in sorted(word_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"  • {k:<15} : {v}회")

def main():
    corpus = [
        "Apache Spark is a unified analytics engine",
        "Spark distributed computing with Apache Spark RDD and DataFrame",
        "Spark provides high performance big data processing"
    ]
    simulate_rdd_wordcount(corpus)
    print("\n🎉 Level 1 - 02 실습 완료!")

if __name__ == "__main__":
    main()
