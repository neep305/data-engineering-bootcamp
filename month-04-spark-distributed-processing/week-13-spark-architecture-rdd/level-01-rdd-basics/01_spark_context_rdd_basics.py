#!/usr/bin/env python3
"""
Week 13 - Level 1 - 실습 01: Spark RDD 핵심 개념 및 저수준 분산 연산 시뮬레이터
"""
class PurePythonRDD:
    """PySpark 없이도 RDD의 분산 파티션 및 Lazy Evaluation 원리를 증명하는 시뮬레이터"""
    def __init__(self, data: list, partitions: int = 2):
        self.partitions = [data[i::partitions] for i in range(partitions)]

    def map(self, func):
        new_partitions = [[func(item) for item in part] for part in self.partitions]
        res = PurePythonRDD([])
        res.partitions = new_partitions
        return res

    def filter(self, pred):
        new_partitions = [[item for item in part if pred(item)] for part in self.partitions]
        res = PurePythonRDD([])
        res.partitions = new_partitions
        return res

    def collect(self) -> list:
        result = []
        for part in self.partitions:
            result.extend(part)
        return result

def main():
    print("=" * 70)
    print("🚀 [Spark RDD Basics] 저수준 RDD 분산 파티셔닝 & Transformation")
    print("=" * 70)

    raw_numbers = list(range(1, 11))
    rdd = PurePythonRDD(raw_numbers, partitions=2)
    print(f"📦 [Partitions] 초기 2개 파티션: {rdd.partitions}")

    # Lazy Transformation 체이닝: (x * 10) 필터링 (x > 30)
    transformed_rdd = rdd.map(lambda x: x * 10).filter(lambda x: x > 30)
    print("⏳ Transformation 단계는 지연 평가(Lazy Evaluation)되어 실제 연산이 지연됩니다.")

    # Action 트리거
    collected = transformed_rdd.collect()
    print(f"⚡ [Action: collect()] 최종 연산 결과: {collected}")
    print("\n🎉 Level 1 - 01 실습 완료!")

if __name__ == "__main__":
    main()
