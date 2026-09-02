#!/usr/bin/env python3
"""
Week 17 - Level 3 - 실습 01: Consumer Group Rebalance (Eager vs Cooperative Sticky)
"""
def explain_consumer_rebalance():
    print("=" * 75)
    print("🚀 [Kafka Consumer Rebalance] 리밸런스 프로토콜 발전 과정")
    print("=" * 75)

    protocols = [
        ("1. Eager Rebalance (레거시)", "리밸런스 발생 시 모든 컨슈머가 소비를 일시 전면 중단(Stop-the-world)하고 파티션을 백지상태에서 재할당 ➔ 큰 지연(Lag) 유발"),
        ("2. Cooperative Sticky Rebalance (최신)", "이동이 필요한 파티션만 점진적으로 재배치하고, 나머지 정상 파티션은 멈춤 없이 지속 소비 ➔ 무중단 스트리밍 달성")
    ]

    for name, desc in protocols:
        print(f"📌 {name}")
        print(f"   {desc}\n")

    print("💡 최신 권장 설정:")
    print("   partition.assignment.strategy = org.apache.kafka.clients.consumer.CooperativeStickyAssignor")

def main():
    explain_consumer_rebalance()
    print("🎉 Level 3 - 01 실습 완료!")

if __name__ == "__main__":
    main()
