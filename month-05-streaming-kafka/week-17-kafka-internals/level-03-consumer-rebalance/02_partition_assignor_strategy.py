#!/usr/bin/env python3
"""
Week 17 - Level 3 - 실습 02: 파티션 할당 전략 (Partition Assignor) 시뮬레이션
"""
def simulate_partition_assignment(num_partitions: int = 6, num_consumers: int = 3):
    print("=" * 75)
    print(f"🚀 [Partition Assignment] {num_partitions}개 파티션 ➔ {num_consumers}개 컨슈머 할당")
    print("=" * 75)

    # 1. RoundRobinAssignor
    rr_map = {f"Consumer-{i+1}": [] for i in range(num_consumers)}
    for p in range(num_partitions):
        c_idx = p % num_consumers
        rr_map[f"Consumer-{c_idx+1}"].append(f"P-{p}")

    print("📊 [RoundRobin Assignor 결과]:")
    for c, parts in rr_map.items():
        print(f"  • {c:<12} ➔ 할당 파티션: {parts}")

    print("\n💡 원칙: 컨슈머 수가 파티션 수보다 많으면 남는 컨슈머는 '유휴(Idle)' 상태가 됩니다.")

def main():
    simulate_partition_assignment()
    print("\n🎉 Level 3 - 02 실습 완료!")

if __name__ == "__main__":
    main()
