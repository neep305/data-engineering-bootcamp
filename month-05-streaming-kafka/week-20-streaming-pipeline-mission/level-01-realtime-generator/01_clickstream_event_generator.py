#!/usr/bin/env python3
"""Week 20 - Level 1 - 실습 01: 실시간 클릭/결제 이벤트 스트림 시뮬레이터"""
import json
import random
import time
from datetime import datetime, timezone

from confluent_kafka import Producer

BOOTSTRAP = "localhost:9092"
TOPIC = "w20.clickstream"

COUNTRIES = ["KR", "KR", "KR", "US", "JP", "CN"]  # KR 비중을 높인 현실적 분포
DEVICES = ["ios", "android", "web", "tablet"]
EVENT_TYPES = ["CLICK", "PAYMENT"]


def _rand_ip() -> str:
    return ".".join(str(random.randint(1, 254)) for _ in range(4))


def make_event(seq: int) -> dict:
    """현실적인 클릭스트림/결제 이벤트 1건 생성 (README 과제: ip_address, device_type 포함)."""
    etype = random.choices(EVENT_TYPES, weights=[0.6, 0.4])[0]
    # 결제는 금액을 가지며, 드물게 음수(오류/공격)나 초고액(이상거래)이 섞인다.
    if etype == "PAYMENT":
        roll = random.random()
        if roll < 0.05:
            amount = -random.randint(1, 5000)          # 음수 결제 (이상)
        elif roll < 0.10:
            amount = random.randint(1_000_000, 3_000_000)  # 초고액 (이상)
        else:
            amount = random.randint(1_000, 200_000)    # 정상 결제
    else:
        amount = 0
    return {
        "order_id": f"W20-EVT-{seq:05d}",
        "user_id": f"USER-{random.randint(100, 130)}",
        "amount": amount,
        "country": random.choice(COUNTRIES),
        "event_type": etype,
        "ip_address": _rand_ip(),
        "device_type": random.choice(DEVICES),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


def produce_clickstream_events(num_events: int = 500, topic: str = TOPIC,
                               bootstrap: str = BOOTSTRAP) -> dict:
    """confluent-kafka Producer로 실제 브로커에 이벤트를 방출하고 배달을 콜백으로 확인한다."""
    print("=" * 75)
    print("🚀 [Real-Time Generator] 실시간 클릭/결제 이벤트 스트림 → Kafka")
    print("=" * 75)
    print(f"📌 브로커: {bootstrap} | 토픽: {topic} | 목표 방출: {num_events}건")

    delivered = {"ok": 0, "err": 0}

    def on_delivery(err, msg):
        if err is not None:
            delivered["err"] += 1
        else:
            delivered["ok"] += 1

    producer = Producer({
        "bootstrap.servers": bootstrap,
        "acks": "all",              # 리더+ISR 확인 (내구성)
        "enable.idempotence": True, # 멱등 프로듀서 → 중복/유실 방지
    })

    generated = 0
    for i in range(1, num_events + 1):
        ev = make_event(i)
        producer.produce(
            topic,
            key=ev["user_id"].encode(),
            value=json.dumps(ev).encode("utf-8"),
            callback=on_delivery,
        )
        generated += 1
        producer.poll(0)  # 배달 콜백을 주기적으로 처리
        if i % 100 == 0:
            print(f"  📤 [Emit] {i}건 송신... (in-flight 배달 처리 중)")

    remaining = producer.flush(15)  # 남은 메시지 배달 완료까지 대기
    print(f"\n📊 방출 {generated}건 | 배달 성공 {delivered['ok']}건 | "
          f"실패 {delivered['err']}건 | flush 잔여 {remaining}건")

    assert remaining == 0, "⚠️ flush 후에도 미배달 메시지가 남았습니다."
    assert delivered["err"] == 0, "⚠️ 배달 실패한 메시지가 존재합니다."
    assert delivered["ok"] == generated, "⚠️ 방출 건수와 배달 건수가 일치하지 않습니다."
    print("✅ [PASS] 방출 == 배달 (produced == delivered) 무결성 확인!")
    return {"generated": generated, "delivered": delivered["ok"], "topic": topic}


def main():
    stats = produce_clickstream_events(500)
    print(f"\n💡 실제 Kafka 토픽 '{stats['topic']}'에 {stats['delivered']}건이 durable 하게 적재되었습니다.")
    print("🎉 Level 1 - 01 실습 완료!")


if __name__ == "__main__":
    main()
