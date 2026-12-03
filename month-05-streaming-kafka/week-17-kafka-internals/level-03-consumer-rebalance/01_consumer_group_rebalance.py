#!/usr/bin/env python3
"""
Week 17 - Level 3 - 실습 01: Eager vs Cooperative Sticky 무중단 리밸런스

실제 브로커에 6개 파티션 토픽을 만들고, cooperative-sticky 전략의 컨슈머 A 를
띄워 6개 파티션을 모두 소유하게 한 뒤, 동일 그룹의 컨슈머 B 를 추가로 투입하여
'실제 리밸런스'가 발생하도록 합니다. on_assign / on_revoke 콜백이 실제로 호출되며
파티션이 두 컨슈머에 분산되는 과정을 관찰합니다.
"""
import os
import sys
import time

from confluent_kafka import Consumer, Producer

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from w17_common import BOOTSTRAP, get_admin, recreate_topic  # noqa: E402

TOPIC = "w17.rebalance-topic"
GROUP = "w17-rebal"
NUM_PARTITIONS = 6


def make_consumer(name: str) -> Consumer:
    consumer = Consumer(
        {
            "bootstrap.servers": BOOTSTRAP,
            "group.id": GROUP,
            "auto.offset.reset": "earliest",
            "partition.assignment.strategy": "cooperative-sticky",
            "enable.auto.commit": True,
        }
    )

    def on_assign(c, partitions):
        if partitions:
            print(f"   🟢 [{name}] on_assign  (+{len(partitions)}): {[p.partition for p in partitions]}")
        c.incremental_assign(partitions)

    def on_revoke(c, partitions):
        if partitions:
            print(f"   🔴 [{name}] on_revoke  (-{len(partitions)}): {[p.partition for p in partitions]}")
        c.incremental_unassign(partitions)

    consumer.subscribe([TOPIC], on_assign=on_assign, on_revoke=on_revoke)
    return consumer


def owned(consumer: Consumer) -> set[int]:
    return {tp.partition for tp in consumer.assignment()}


def poll_until(consumers, predicate, timeout_s: float):
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        for c in consumers:
            c.poll(0.3)
        if predicate():
            return True
    return False


def main():
    print("=" * 75)
    print("🚀 [Kafka Consumer Rebalance] Cooperative Sticky 무중단 리밸런스 실증")
    print("=" * 75)

    admin = get_admin()
    recreate_topic(admin, TOPIC, num_partitions=NUM_PARTITIONS, replication_factor=1)

    producer = Producer({"bootstrap.servers": BOOTSTRAP})
    for i in range(60):
        producer.produce(TOPIC, key=f"k-{i}", value=f"msg-{i}")
    producer.flush(15)
    print(f"📤 '{TOPIC}' (6 파티션)에 60개 메시지 생산")

    consumer_a = make_consumer("Consumer-A")
    consumer_b = None
    try:
        print("\n[1단계] 컨슈머 A 단독 투입 → 6개 파티션 전체 소유 기대")
        assert poll_until([consumer_a], lambda: len(owned(consumer_a)) == NUM_PARTITIONS, 30), (
            "컨슈머 A 가 6개 파티션을 모두 소유하지 못함"
        )
        print(f"   ✅ A 소유 파티션: {sorted(owned(consumer_a))}")

        print("\n[2단계] 동일 그룹에 컨슈머 B 투입 → 실제 리밸런스 발생, 파티션 분산")
        consumer_b = make_consumer("Consumer-B")

        def both_balanced():
            a, b = owned(consumer_a), owned(consumer_b)
            return len(a) > 0 and len(b) > 0 and not (a & b) and (a | b) == set(range(NUM_PARTITIONS))

        assert poll_until([consumer_a, consumer_b], both_balanced, 45), (
            "두 컨슈머 간 6개 파티션 분산 리밸런스가 완료되지 않음"
        )

        a_owned, b_owned = owned(consumer_a), owned(consumer_b)
        print(f"\n   ✅ 리밸런스 완료 후:")
        print(f"      • Consumer-A ➔ {sorted(a_owned)} ({len(a_owned)}개)")
        print(f"      • Consumer-B ➔ {sorted(b_owned)} ({len(b_owned)}개)")

        # 자체 검증: 겹치지 않는(disjoint) 비어있지 않은 부분집합의 합집합 = 6
        assert not (a_owned & b_owned), "두 컨슈머의 파티션이 겹치면 안 됨(disjoint)"
        assert a_owned and b_owned, "각 컨슈머는 최소 1개 파티션을 소유해야 함"
        assert (a_owned | b_owned) == set(range(NUM_PARTITIONS)), "합집합이 6개 파티션 전체여야 함"
        print("   ✅ 자체 검증 통과: 두 컨슈머가 겹치지 않는 부분집합으로 6개 전체를 분담")
    finally:
        consumer_a.close()
        if consumer_b is not None:
            consumer_b.close()

    print("\n💡 Eager: 리밸런스 시 전원이 소비 중단(stop-the-world) 후 백지 재할당.")
    print("💡 Cooperative Sticky: 이동이 필요한 파티션만 점진 재배치 → 나머지는 무중단 소비.")
    print("🎉 Level 3 - 01 실습 완료!")


if __name__ == "__main__":
    main()
