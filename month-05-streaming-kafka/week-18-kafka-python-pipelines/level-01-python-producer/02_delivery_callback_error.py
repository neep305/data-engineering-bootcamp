#!/usr/bin/env python3
"""
Week 18 - Level 1 - 실습 02: Producer Delivery Report 콜백 및 에러 핸들링

실제 on_delivery 콜백이 err vs msg 를 검사하여 성공 시 partition/offset 을 기록하고
실패 시 에러를 로깅한다. message.max.bytes 를 작게 잡아 초대형 메시지로
MSG_SIZE_TOO_LARGE 실패 경로를 실제로 유발하고, 콜백이 이를 잡아내는지 확인한다.
"""
import json

from confluent_kafka import Producer, KafkaException, KafkaError
from confluent_kafka.admin import AdminClient, NewTopic

BROKER = "localhost:9092"
TOPIC = "w18.events"
MAX_BYTES = 1000  # 프로듀서 로컬 메시지 크기 상한 (초과 시 MSG_SIZE_TOO_LARGE)


def ensure_topics(names, num_partitions=1):
    admin = AdminClient({"bootstrap.servers": BROKER})
    futures = admin.create_topics(
        [NewTopic(n, num_partitions=num_partitions, replication_factor=1) for n in names]
    )
    for name, f in futures.items():
        try:
            f.result()
        except KafkaException as e:
            if e.args[0].code() != KafkaError.TOPIC_ALREADY_EXISTS:
                raise


def run():
    print("=" * 75)
    print("🚀 [Delivery Report Callback] 비동기 콜백을 통한 브로커 수신 확인")
    print("=" * 75)

    ensure_topics([TOPIC])

    results = {"ok": [], "err": []}

    def delivery_report(err, msg):
        if err is not None:
            results["err"].append(err)
            print(f"  🚨 [Delivery Failed] 원인: {err} (code={err.code()})")
            print("     👉 재시도 큐 적재 또는 알림 발송 수행")
        else:
            results["ok"].append((msg.partition(), msg.offset()))
            print(f"  ✅ [Delivered] Partition: {msg.partition()}, Offset: {msg.offset()}")

    producer = Producer({
        "bootstrap.servers": BROKER,
        "client.id": "w18-callback-demo",
        "message.max.bytes": MAX_BYTES,
    })

    # 1. 정상 케이스 3건
    print("--- [시나리오 1: 정상 수신] ---")
    for i in range(3):
        payload = json.dumps({"event_id": f"E{i}", "ok": True}).encode("utf-8")
        producer.produce(TOPIC, key=f"k{i}".encode(), value=payload, on_delivery=delivery_report)
    producer.flush(15)

    # 2. 실패 케이스: message.max.bytes 초과 초대형 메시지
    print(f"\n--- [시나리오 2: 초대형 메시지 -> MSG_SIZE_TOO_LARGE (>{MAX_BYTES}B)] ---")
    oversized = json.dumps({"blob": "X" * 5000}).encode("utf-8")
    try:
        producer.produce(TOPIC, key=b"big", value=oversized, on_delivery=delivery_report)
        producer.flush(15)
    except KafkaException as e:
        # librdkafka는 크기 초과를 produce() 호출 시점에 동기 예외로 던질 수 있다
        results["err"].append(e.args[0])
        print(f"  🚨 [Produce 동기 예외] {e.args[0]} (code={e.args[0].code()})")

    print("-" * 75)
    print(f"✅ 성공 {len(results['ok'])}건 (offset 확보), 실패 {len(results['err'])}건 콜백/예외 감지")

    assert len(results["ok"]) == 3, f"정상 발송 {len(results['ok'])} != 3"
    assert all(off >= 0 for _, off in results["ok"]), "성공 메시지에 offset 이 없음"
    assert len(results["err"]) >= 1, "초대형 메시지 실패가 감지되지 않음"
    print("🔎 [검증] 정상 3건 모두 offset 보유 + 초대형 1건 에러 리포트 ✔")


def main():
    run()
    print("\n🎉 Level 1 - 02 실습 완료!")


if __name__ == "__main__":
    main()
