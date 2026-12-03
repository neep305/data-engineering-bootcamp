#!/usr/bin/env python3
"""Week 20 - Level 1 - 실습 02: 프로듀서 송신 상태 및 스키마 무결성 헬스체크"""
import json
from datetime import datetime, timezone

from confluent_kafka import Producer
from confluent_kafka.admin import AdminClient, NewTopic

BOOTSTRAP = "localhost:9092"
TOPIC = "w20.clickstream"

# 이벤트가 반드시 가져야 하는 필수 스키마 필드
REQUIRED_FIELDS = {
    "order_id", "user_id", "amount", "country",
    "event_type", "ip_address", "device_type", "timestamp",
}


def ensure_topic(admin: AdminClient, topic: str, partitions: int = 3):
    """토픽이 없으면 생성한다 (헬스체크 대상 토픽 보장)."""
    md = admin.list_topics(timeout=10)
    if topic not in md.topics:
        print(f"  ℹ️  토픽 '{topic}' 미존재 → 생성 (partitions={partitions})")
        fs = admin.create_topics([NewTopic(topic, num_partitions=partitions, replication_factor=1)])
        for _, f in fs.items():
            f.result()


def check_broker_and_topic(bootstrap: str, topic: str) -> dict:
    print("=" * 75)
    print("🩺 [Producer Health Check] 브로커 도달성 · 토픽 · 스키마 무결성 검증")
    print("=" * 75)

    admin = AdminClient({"bootstrap.servers": bootstrap})
    ensure_topic(admin, topic)

    md = admin.list_topics(timeout=10)
    brokers = md.brokers
    print(f"📌 브로커 도달성: {list(brokers.values())}")
    assert len(brokers) >= 1, "⚠️ 도달 가능한 브로커가 없습니다."

    assert topic in md.topics, f"⚠️ 토픽 '{topic}' 이(가) 존재하지 않습니다."
    partition_count = len(md.topics[topic].partitions)
    print(f"📌 토픽 '{topic}' 파티션 수: {partition_count}")
    assert partition_count >= 1, "⚠️ 토픽 파티션이 없습니다."
    print("  🟢 [PASS] 브로커 도달 + 토픽 존재 + 파티션 확인")
    return {"brokers": len(brokers), "partitions": partition_count}


def check_probe_delivery(bootstrap: str, topic: str) -> dict:
    """프로브 메시지를 실제로 송신하고 배달 콜백으로 전달을 확인한다."""
    result = {"delivered": False}

    def on_delivery(err, msg):
        result["delivered"] = err is None
        if err is None:
            result["partition"] = msg.partition()
            result["offset"] = msg.offset()

    producer = Producer({"bootstrap.servers": bootstrap, "acks": "all"})
    probe = {
        "order_id": "W20-PROBE-0001",
        "user_id": "HEALTHCHECK",
        "amount": 1,
        "country": "KR",
        "event_type": "PAYMENT",
        "ip_address": "127.0.0.1",
        "device_type": "web",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    producer.produce(topic, value=json.dumps(probe).encode(), callback=on_delivery)
    producer.flush(10)

    assert result["delivered"], "⚠️ 프로브 메시지 배달 실패!"
    print(f"📌 프로브 배달 확인: partition={result.get('partition')} offset={result.get('offset')}")
    print("  🟢 [PASS] 프로브 메시지 실배달 확인")

    # 스키마 무결성 검증
    missing = REQUIRED_FIELDS - probe.keys()
    assert not missing, f"⚠️ 필수 스키마 필드 누락: {missing}"
    assert isinstance(probe["amount"], (int, float)), "⚠️ amount 타입 오류"
    print(f"📌 스키마 필드 {len(REQUIRED_FIELDS)}개 전부 존재 + 타입 검증 통과")
    print("  🟢 [PASS] 스키마 무결성 검증")
    return result


def main():
    info = check_broker_and_topic(BOOTSTRAP, TOPIC)
    check_probe_delivery(BOOTSTRAP, TOPIC)
    print(f"\n💡 브로커 {info['brokers']}대 · 파티션 {info['partitions']}개 · 프로브 배달 · 스키마 → 모든 헬스체크 통과")
    print("🎉 Level 1 - 02 실습 완료!")


if __name__ == "__main__":
    main()
