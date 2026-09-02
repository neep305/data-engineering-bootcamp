#!/usr/bin/env python3
"""
Week 15 - Level 4 - 실습 01: Adaptive Query Execution (AQE)의 3가지 런타임 동적 최적화
"""
def explain_aqe_features():
    print("=" * 75)
    print("🚀 [Adaptive Query Execution] Spark 3.0+ AQE 런타임 최적화 메커니즘")
    print("=" * 75)

    features = [
        ("1. Coalesce Shuffle Partitions", "spark.sql.adaptive.coalescePartitions.enabled=true", "Map Stage가 끝난 직후 실제 셔플 데이터 크기를 확인하여 너무 작게 쪼개진 셔플 파티션들을 런타임에 자동 병합"),
        ("2. Convert SMJ to BHJ", "spark.sql.adaptive.autoBroadcastJoinThreshold", "조인 전 필터링된 한쪽 테이블 크기가 10MB 이하로 줄어들면 런타임에 Sort-Merge Join을 Broadcast Hash Join으로 동적 전환"),
        ("3. Optimize Skew Join", "spark.sql.adaptive.skewJoin.enabled=true", "특정 셔플 파티션이 임계치보다 비대해지면(Skew), 런타임에 해당 파티션만 N개로 잘라내어 다른 파티션과 병렬 조인")
    ]

    for name, conf, desc in features:
        print(f"✨ [{name}]")
        print(f"   설정: {conf}")
        print(f"   효과: {desc}\n")

def main():
    explain_aqe_features()
    print("🎉 Level 4 - 01 실습 완료!")

if __name__ == "__main__":
    main()
