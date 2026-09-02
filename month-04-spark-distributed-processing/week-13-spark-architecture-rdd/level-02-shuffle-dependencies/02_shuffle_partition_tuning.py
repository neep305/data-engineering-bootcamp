#!/usr/bin/env python3
"""
Week 13 - Level 2 - 실습 02: spark.sql.shuffle.partitions 최적 설정 가이드
"""
def calculate_optimal_shuffle_partitions(dataset_size_gb: float, target_partition_size_mb: int = 128):
    print("=" * 75)
    print(f"📊 [Shuffle Partition Calculator] {dataset_size_gb} GB 데이터 처리 기준")
    print("=" * 75)

    dataset_size_mb = dataset_size_gb * 1024
    recommended_partitions = max(1, int(dataset_size_mb / target_partition_size_mb))

    print(f"📌 Spark 기본 설정값 (spark.sql.shuffle.partitions=200):")
    if dataset_size_gb < 1.0:
        print("  ⚠️ 소용량 데이터(1GB 미만)에서 200개 파티션은 수많은 소형 태스크(Overhead) 생성으로 실행 속도 급저하!")
    elif dataset_size_gb > 100.0:
        print("  🚨 대용량 데이터(100GB 이상)에서 200개 파티션은 파티션당 500MB+ 초과로 OOM(Out Of Memory) 발생!")

    print(f"\n💡 [권장 튜닝값]: spark.sql.shuffle.partitions = {recommended_partitions}")
    print(f"   (각 파티션 크기를 약 {target_partition_size_mb}MB로 유지하여 GC 부하 최소화 및 CPU 코어 활용 극대화)")

def main():
    print("--- [시나리오 1: 소용량 개발 환경 (100MB)] ---")
    calculate_optimal_shuffle_partitions(0.1)

    print("\n--- [시나리오 2: 프로덕션 대용량 배치 (50GB)] ---")
    calculate_optimal_shuffle_partitions(50.0)

    print("\n🎉 Level 2 - 02 실습 완료!")

if __name__ == "__main__":
    main()
