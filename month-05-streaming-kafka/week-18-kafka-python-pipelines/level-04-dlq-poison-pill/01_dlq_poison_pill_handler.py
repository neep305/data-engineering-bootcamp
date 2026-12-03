#!/usr/bin/env python3
"""
Week 18 - Level 4 - 실습 01: 독약 메시지(Poison Pill) 방어 및 DLQ 격리

정상 JSON 과 고의로 손상된 독약 메시지를 w18.raw 에 섞어 발행한다.
컨슈머는 json.loads + 유효성 검증을 시도하고, 실패하면 원본 메시지를 헤더(에러 사유,
원본 topic/partition/offset)와 함께 w18.raw.dlq 로 우회 적재한 뒤 오프셋을 커밋한다.
덕분에 컨슈머는 불량 메시지에도 크래시 루프에 빠지지 않고 계속 전진한다.
"""
import json
import time

from confluent_kafka import Producer, Consumer, TopicPartition, KafkaException, KafkaError
from confluent_kafka.admin import AdminClient, NewTopic

BROKER = "localhost:9092"
RAW_TOPIC = "w18.raw"
DLQ_TOPIC = "w18.raw.dlq"
GROUP = "w18-dlq-consumer"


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


def seed_mixed():
    """정상 + 독약(구문 오류/비즈니스 룰 위반) 메시지 혼합 발행."""
    p = Producer({"bootstrap.servers": BROKER})
    messages = [
        b'{"event_id": "E101", "amount": 50000}',   # 정상
        b'INVALID_CORRUPTED_JSON_DATA{{{',           # 독약 1: 파싱 불가
        b'{"event_id": "E102", "amount": -999}',     # 독약 2: 음수 (비즈니스 룰 위반)
        b'{"event_id": "E103", "amount": 120000}',   # 정상
        b'\xff\xfe\x00bad-bytes',                     # 독약 3: 깨진 바이트
        b'{"amount": 10}',                            # 독약 4: 필수 필드(event_id) 누락
        b'{"event_id": "E104", "amount": 3000}',     # 정상
    ]
    for m in messages:
        p.produce(RAW_TOPIC, value=m)
    p.flush(20)
    return len(messages)


def run():
    print("=" * 75)
    print("🚀 [DLQ Pattern] 독약 메시지로 인한 컨슈머 무한 크래시 루프 방어")
    print("=" * 75)

    recreate_topic(RAW_TOPIC)
    recreate_topic(DLQ_TOPIC)
    total = seed_mixed()
    print(f"📌 시드: 정상+독약 혼합 {total}건 -> {RAW_TOPIC}")

    consumer = Consumer({
        "bootstrap.servers": BROKER,
        "group.id": GROUP,
        "enable.auto.commit": False,
        "auto.offset.reset": "earliest",
    })
    consumer.subscribe([RAW_TOPIC])
    dlq_producer = Producer({"bootstrap.servers": BROKER})

    mart = []          # 정상 데이터 마트 (in-memory)
    dlq_count = 0
    processed = 0
    idle = 0
    try:
        while processed < total and idle < 15:
            msg = consumer.poll(1.0)
            if msg is None:
                idle += 1
                continue
            if msg.error():
                raise KafkaException(msg.error())
            idle = 0
            processed += 1
            try:
                event = json.loads(msg.value())
                if "event_id" not in event or float(event.get("amount", 0)) < 0:
                    raise ValueError(f"비즈니스 룰 위반: {event}")
                mart.append(event)
                print(f"  🟢 [정상] {event['event_id']} 마트 적재")
            except Exception as ex:
                # 원본 메시지를 헤더와 함께 DLQ 로 우회 (컨슈머는 죽지 않음)
                dlq_producer.produce(
                    DLQ_TOPIC,
                    value=msg.value(),
                    headers=[
                        ("error_reason", str(ex).encode("utf-8")),
                        ("origin_topic", msg.topic().encode()),
                        ("origin_partition", str(msg.partition()).encode()),
                        ("origin_offset", str(msg.offset()).encode()),
                    ],
                )
                dlq_producer.flush(10)
                dlq_count += 1
                print(f"  🚨 [DLQ 격리] offset={msg.offset()} 원인: {ex}")
            # 성공/격리 무관하게 오프셋 커밋 ➔ 크래시 루프 방지
            consumer.commit(msg, asynchronous=False)

        committed = consumer.committed([TopicPartition(RAW_TOPIC, 0)], timeout=10)[0]
        low, high = consumer.get_watermark_offsets(TopicPartition(RAW_TOPIC, 0), timeout=10)
    finally:
        consumer.close()

    # DLQ 토픽을 되읽어 실제로 독약이 격리됐는지 확인
    dlq_reader = Consumer({
        "bootstrap.servers": BROKER,
        "group.id": "w18-dlq-reader",
        "enable.auto.commit": False,
        "auto.offset.reset": "earliest",
    })
    dlq_reader.subscribe([DLQ_TOPIC])
    dlq_seen = []
    idle = 0
    try:
        while len(dlq_seen) < dlq_count and idle < 15:
            msgs = dlq_reader.consume(num_messages=100, timeout=1.0)
            if not msgs:
                idle += 1
                continue
            idle = 0
            for m in msgs:
                if m.error():
                    raise KafkaException(m.error())
                reason = dict(m.headers() or {}).get("error_reason", b"").decode()
                dlq_seen.append(reason)
    finally:
        dlq_reader.close()

    print("-" * 75)
    print(f"✅ 처리 {processed}건 / 정상 마트 {len(mart)}건 / DLQ 격리 {dlq_count}건")
    print(f"✅ DLQ 토픽 되읽기: {len(dlq_seen)}건 확인 (스트리밍 무중단 유지)")
    print(f"📌 커밋 오프셋={committed.offset}, HWM={high} ➔ 모든 오프셋 전진 완료")

    assert processed == total, f"처리 {processed} != 전체 {total}"
    assert len(mart) + dlq_count == total, f"정상+DLQ({len(mart)+dlq_count}) != 전체 {total}"
    assert committed.offset == high, f"커밋 오프셋 {committed.offset} != HWM {high} (컨슈머 멈춤)"
    assert len(dlq_seen) == dlq_count, f"DLQ 실제 적재 {len(dlq_seen)} != {dlq_count}"
    print(f"🔎 [검증] good({len(mart)})+dlq({dlq_count})==total({total}) & DLQ 실적재 확인 & 무정지 ✔")


def main():
    run()
    print("\n🎉 Level 4 - 01 실습 완료!")


if __name__ == "__main__":
    main()
