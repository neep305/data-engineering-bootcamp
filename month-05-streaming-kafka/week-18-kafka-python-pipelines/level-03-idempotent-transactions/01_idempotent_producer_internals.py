#!/usr/bin/env python3
"""
Week 18 - Level 3 - 실습 01: 멱등성 프로듀서(Idempotent Producer) 내부 중복 제거

enable.idempotence=true 로 프로듀서를 열면 브로커가 PID(Producer ID) + Sequence Number 로
파티션별 중복을 제거한다. acks=all / retries / max.in.flight<=5 가 자동 강제되어
네트워크 재전송(Retry)이 일어나도 브로커가 이미 기록된 (PID, Seq)를 보고 중복을 버린다.
실제로 메시지를 발송한 뒤 되읽어 고유 id 개수로 무중복을 검증한다.
"""
import json
import time

from confluent_kafka import Producer, Consumer, TopicPartition, KafkaException, KafkaError
from confluent_kafka.admin import AdminClient, NewTopic

BROKER = "localhost:9092"
TOPIC = "w18.idem"
GROUP = "w18-idem-verify-group"
N_MESSAGES = 500


def recreate_topic(name, num_partitions=1):
    admin = AdminClient({"bootstrap.servers": BROKER})
    if name in admin.list_topics(timeout=10).topics:
        for _, f in admin.delete_topics([name], operation_timeout=30).items():
            try:
                f.result()
            except KafkaException:
                pass
        for _ in range(30):
            if name not in admin.list_topics(timeout=10).topics:
                break
            time.sleep(0.5)
    for _ in range(30):
        fs = admin.create_topics([NewTopic(name, num_partitions, 1)])
        try:
            fs[name].result()
            return
        except KafkaException as e:
            if e.args[0].code() == KafkaError.TOPIC_ALREADY_EXISTS:
                time.sleep(0.5)
                continue
            raise


def run():
    print("=" * 75)
    print("🚀 [Idempotent Producer] PID & Sequence Number 기반 브로커 중복 제거")
    print("=" * 75)

    recreate_topic(TOPIC)

    print("📌 enable.idempotence=true 활성화 시 자동 강제되는 설정:")
    print("   • acks=all              (모든 in-sync 복제본 ACK)")
    print("   • retries=INT_MAX       (재전송 무제한)")
    print("   • max.in.flight<=5      (순서 보장을 위한 in-flight 제한)")
    print("💡 브로커는 (PID, 파티션, Seq)로 중복을 감지 ➔ 재전송돼도 디스크에 1회만 기록")

    delivered = {"ok": 0}

    def cb(err, msg):
        if err is None:
            delivered["ok"] += 1

    producer = Producer({
        "bootstrap.servers": BROKER,
        "client.id": "w18-idempotent-producer",
        "enable.idempotence": True,
        # 아래는 idempotence 가 강제하는 값들을 명시적으로 재확인
        "acks": "all",
        "max.in.flight.requests.per.connection": 5,
    })

    for i in range(1, N_MESSAGES + 1):
        producer.produce(TOPIC, key=f"k{i}".encode(),
                         value=json.dumps({"id": i}).encode(), on_delivery=cb)
        producer.poll(0)
    producer.flush(30)
    print(f"✅ 발송 성공(ACK): {delivered['ok']}건 (재전송이 있어도 브로커가 중복 제거)")

    # 되읽어 고유 id 개수로 무중복 검증
    consumer = Consumer({
        "bootstrap.servers": BROKER,
        "group.id": GROUP,
        "enable.auto.commit": False,
        "auto.offset.reset": "earliest",
    })
    consumer.subscribe([TOPIC])
    seen = set()
    idle = 0
    try:
        while len(seen) < N_MESSAGES and idle < 15:
            msgs = consumer.consume(num_messages=500, timeout=1.0)
            if not msgs:
                idle += 1
                continue
            idle = 0
            for m in msgs:
                if m.error():
                    raise KafkaException(m.error())
                seen.add(json.loads(m.value())["id"])
        low, high = consumer.get_watermark_offsets(TopicPartition(TOPIC, 0), timeout=10)
    finally:
        consumer.close()

    print("-" * 75)
    print(f"✅ 되읽기 결과: 고유 id {len(seen)}개 / 파티션 총 오프셋(HWM) {high}")

    assert delivered["ok"] == N_MESSAGES, f"발송 {delivered['ok']} != {N_MESSAGES}"
    assert len(seen) == N_MESSAGES, f"고유 id {len(seen)} != {N_MESSAGES}"
    assert high == N_MESSAGES, f"HWM {high} != {N_MESSAGES} (중복 기록 발생 의심)"
    print(f"🔎 [검증] delivered({delivered['ok']})==produced==unique({len(seen)})==HWM({high}) ➔ 무중복 ✔")


def main():
    run()
    print("\n🎉 Level 3 - 01 실습 완료!")


if __name__ == "__main__":
    main()
