#!/usr/bin/env python3
"""
Week 17 - Level 1 - 실습 02: At-Least-Once vs Exactly-Once 전달 보장

실제 브로커에 N 개 메시지를 생산한 뒤, 수동 커밋(enable.auto.commit=false)
컨슈머로 At-Least-Once 를 재현합니다.
  1) 메시지를 처리했지만 커밋 직전에 크래시가 발생하는 상황을 재현
     (커밋하지 않고 컨슈머를 닫음)
  2) 동일 그룹으로 재시작하면 커밋된 오프셋이 없어 메시지를 재처리(중복)
  3) 정상적으로 커밋한 뒤 재시작하면 재처리가 발생하지 않음
을 실제 오프셋 동작으로 보여줍니다.
"""
import os
import sys

from confluent_kafka import Consumer, Producer

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from w17_common import BOOTSTRAP, get_admin, recreate_topic  # noqa: E402

TOPIC = "w17.orders"
GROUP = "w17-orders-alo"
N = 10


def produce_orders(n: int) -> int:
    producer = Producer({"bootstrap.servers": BOOTSTRAP, "acks": "all"})
    delivered = {"count": 0}

    def on_delivery(err, msg):
        if err is None:
            delivered["count"] += 1

    for i in range(n):
        producer.produce(TOPIC, key=f"order-{i}", value=f"ORDER-PAYLOAD-{i}", callback=on_delivery)
    producer.flush(15)
    return delivered["count"]


def consume_batch(group: str, commit: bool, max_msgs: int, timeout_s: float = 8.0) -> int:
    """earliest 부터 폴링하여 최대 max_msgs 개를 처리. commit=True 면 처리 후 커밋."""
    import time

    consumer = Consumer(
        {
            "bootstrap.servers": BOOTSTRAP,
            "group.id": group,
            "enable.auto.commit": False,
            "auto.offset.reset": "earliest",
        }
    )
    consumer.subscribe([TOPIC])
    processed = 0
    deadline = time.time() + timeout_s
    try:
        while processed < max_msgs and time.time() < deadline:
            msg = consumer.poll(1.0)
            if msg is None or msg.error():
                continue
            processed += 1  # 비즈니스 처리 완료 지점
            if commit:
                consumer.commit(msg, asynchronous=False)
    finally:
        consumer.close()
    return processed


def main():
    print("=" * 75)
    print("🚀 [Kafka Delivery Semantics] At-Least-Once vs Exactly-Once 실증")
    print("=" * 75)

    admin = get_admin()
    recreate_topic(admin, TOPIC, num_partitions=1, replication_factor=1)

    produced = produce_orders(N)
    print(f"📤 [Produce] '{TOPIC}' 에 {produced}개 메시지 생산 (acks=all)")
    assert produced == N, f"생산 개수 불일치: {produced} != {N}"

    print("\n🔻 [Step 1] At-Least-Once 재현: 처리는 했지만 '커밋 직전 크래시' (commit 생략)")
    first = consume_batch(GROUP, commit=False, max_msgs=N)
    print(f"   처리한 메시지 수: {first} (오프셋 커밋 안 함 → 브로커에는 진행 기록이 없음)")
    assert first == N, "1차에서 N개를 모두 읽어야 함"

    print("\n🔁 [Step 2] 동일 그룹으로 재시작 → 커밋된 오프셋이 없어 처음부터 재처리(중복 발생)")
    second = consume_batch(GROUP, commit=True, max_msgs=N)
    print(f"   재처리한 메시지 수: {second}  ➔ 총 처리 횟수 {first + second} (원본 {N}개 중복 소비)")
    assert second == N, "재시작 시 동일 N개를 재처리해야 함 (At-Least-Once)"

    print("\n✅ [Step 3] 이번엔 정상 커밋 완료 → 동일 그룹 재시작 시 재처리 없음")
    third = consume_batch(GROUP, commit=False, max_msgs=N, timeout_s=5.0)
    print(f"   재시작 후 새로 소비된 메시지 수: {third} (커밋된 오프셋 이후로 신규 메시지 없음)")
    assert third == 0, "정상 커밋 이후에는 재처리가 없어야 함"

    print("\n💡 정리:")
    print("  • At-Most-Once : 처리 前 커밋 → 크래시 시 유실(중복 없음)")
    print("  • At-Least-Once: 처리 後 커밋 → 유실 없음, 크래시 시 중복 가능 (표준 ETL)")
    print("  • Exactly-Once : Idempotent Producer + 트랜잭션 커밋 → 유실·중복 0")
    print("🎉 Level 1 - 02 실습 완료!")


if __name__ == "__main__":
    main()
