#!/usr/bin/env python3
"""
Week 17 - Level 3 - 실습 02: RoundRobin vs Range vs Cooperative-Sticky 파티션 할당

7개 파티션 토픽을 만들고, 3개 컨슈머로 구성된 그룹을 서로 다른
partition.assignment.strategy 로 각각 구동하여 '실제' 파티션 할당 결과를
관찰합니다. (README 과제: 파티션 7개 / 컨슈머 3대의 분배)
"""
import os
import sys
import time

from confluent_kafka import Consumer, Producer

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from w17_common import BOOTSTRAP, get_admin, recreate_topic  # noqa: E402

TOPIC = "w17.assignor-topic"
NUM_PARTITIONS = 7
NUM_CONSUMERS = 3
STRATEGIES = ["range", "roundrobin", "cooperative-sticky"]


def run_strategy(strategy: str) -> dict[str, list[int]]:
    group = f"w17-assignor-{strategy}"
    consumers = []
    for i in range(NUM_CONSUMERS):
        c = Consumer(
            {
                "bootstrap.servers": BOOTSTRAP,
                "group.id": group,
                "auto.offset.reset": "earliest",
                "partition.assignment.strategy": strategy,
            }
        )
        c.subscribe([TOPIC])
        consumers.append(c)

    def total_assigned() -> int:
        return len({tp.partition for c in consumers for tp in c.assignment()})

    try:
        deadline = time.time() + 45
        stable = 0
        while time.time() < deadline:
            for c in consumers:
                c.poll(0.3)
            if total_assigned() == NUM_PARTITIONS:
                stable += 1
                if stable >= 3:  # 몇 라운드 안정적으로 유지되면 확정
                    break
            else:
                stable = 0
        result = {
            f"Consumer-{i+1}": sorted(tp.partition for tp in consumers[i].assignment())
            for i in range(NUM_CONSUMERS)
        }
        return result
    finally:
        for c in consumers:
            c.close()


def main():
    print("=" * 75)
    print(f"🚀 [Partition Assignor] {NUM_PARTITIONS}개 파티션 ➔ {NUM_CONSUMERS}개 컨슈머 할당")
    print("=" * 75)

    admin = get_admin()
    recreate_topic(admin, TOPIC, num_partitions=NUM_PARTITIONS, replication_factor=1)

    producer = Producer({"bootstrap.servers": BOOTSTRAP})
    for i in range(70):
        producer.produce(TOPIC, key=f"k-{i}", value=f"msg-{i}")
    producer.flush(15)
    print(f"📤 '{TOPIC}' (7 파티션)에 70개 메시지 생산\n")

    for strategy in STRATEGIES:
        print(f"📊 [{strategy} Assignor 결과]")
        result = run_strategy(strategy)
        assigned = []
        for name, parts in result.items():
            assigned.extend(parts)
            print(f"  • {name:<12} ➔ 할당 파티션: {parts} ({len(parts)}개)")
        total = sorted(set(assigned))
        assert total == list(range(NUM_PARTITIONS)), (
            f"[{strategy}] 할당 합계 오류: {total} != 0..{NUM_PARTITIONS-1}"
        )
        assert len(assigned) == NUM_PARTITIONS, f"[{strategy}] 중복/누락 없이 7개여야 함"
        print(f"  ✅ 총 할당 파티션 수: {len(assigned)} (검증 통과)\n")

    print("💡 Range: 토픽별로 파티션을 연속 구간으로 컨슈머에 배분 (앞 컨슈머가 여분 흡수).")
    print("💡 RoundRobin: 전체 파티션을 컨슈머에 순환 배분 → 균등성 우수.")
    print("💡 Cooperative-Sticky: 기존 소유를 최대 유지하면서 점진 재배치 → 무중단.")
    print("💡 원칙: 컨슈머 수가 파티션 수보다 많으면 남는 컨슈머는 유휴(Idle) 상태가 됩니다.")
    print("🎉 Level 3 - 02 실습 완료!")


if __name__ == "__main__":
    main()
