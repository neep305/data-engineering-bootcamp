#!/usr/bin/env python3
"""
Week 18 - Level 2 - 실습 01: Python Kafka Consumer 수동 오프셋 커밋 (Manual Commit)

enable.auto.commit=false 로 컨슈머를 열고, poll 루프에서 비즈니스 처리를 끝낸 뒤에만
commit(asynchronous=False)로 오프셋을 수동 커밋한다. 동기(sync) vs 비동기(async) 커밋을
비교하고, committed offset 이 high watermark 까지 전진했는지 브로커에 조회하여 검증한다.
"""
import json
import time

from confluent_kafka import Producer, Consumer, TopicPartition, KafkaException, KafkaError
from confluent_kafka.admin import AdminClient, NewTopic

BROKER = "localhost:9092"
TOPIC = "w18.orders"
GROUP = "w18-dw-sync-group"
N_MESSAGES = 200
BATCH = 50


def recreate_topic(name, num_partitions=1):
    """토픽을 삭제 후 재생성하여 결정적인 오프셋 검증 환경을 만든다."""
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


def seed(n):
    p = Producer({"bootstrap.servers": BROKER})
    for i in range(1, n + 1):
        p.produce(TOPIC, key=f"o{i}".encode(),
                  value=json.dumps({"event_id": f"EVT-{i}", "amount": i * 10}).encode())
    p.flush(20)


def run():
    print("=" * 75)
    print("🚀 [Python Consumer] At-Least-Once 보장을 위한 수동 오프셋 커밋")
    print("=" * 75)

    recreate_topic(TOPIC)
    seed(N_MESSAGES)
    print(f"📌 시드 완료: {N_MESSAGES}건 -> {TOPIC}")
    print("📌 enable.auto.commit=False ➔ 비즈니스 처리 성공 후에만 수동 커밋")

    consumer = Consumer({
        "bootstrap.servers": BROKER,
        "group.id": GROUP,
        "enable.auto.commit": False,
        "auto.offset.reset": "earliest",
    })
    consumer.subscribe([TOPIC])

    consumed = 0
    batch = []
    idle = 0
    try:
        while consumed < N_MESSAGES and idle < 20:
            msg = consumer.poll(1.0)
            if msg is None:
                idle += 1
                continue
            if msg.error():
                raise KafkaException(msg.error())
            idle = 0
            # 비즈니스 처리 스텝: 파싱 + 누적 (DB UPSERT 를 대체)
            json.loads(msg.value())
            batch.append(msg)
            consumed += 1

            if len(batch) >= BATCH:
                # 배치 처리 완료 후 동기 커밋: 브로커 ACK 를 블로킹 대기 (안전, 느림)
                consumer.commit(asynchronous=False)
                print(f"  📌 [Sync Commit] {len(batch)}건 처리 후 동기 커밋 (offset={batch[-1].offset() + 1})")
                batch = []

        if batch:
            # 마지막 잔여 배치: 비동기 커밋 데모 (논블로킹, 처리량 우선)
            consumer.commit(asynchronous=True)
            print(f"  ⚡ [Async Commit] 잔여 {len(batch)}건 비동기 커밋 요청 (논블로킹)")
            # 종료 전 안전하게 동기 커밋으로 확정
            consumer.commit(asynchronous=False)

        # 브로커에 커밋 오프셋 & high watermark 조회
        committed = consumer.committed([TopicPartition(TOPIC, 0)], timeout=10)[0]
        low, high = consumer.get_watermark_offsets(TopicPartition(TOPIC, 0), timeout=10)
    finally:
        consumer.close()

    print("-" * 75)
    print(f"✅ 소비 완료: {consumed}건 / 커밋 오프셋: {committed.offset} / High Watermark: {high}")
    print("💡 Sync 커밋=안전성 우선(블로킹), Async 커밋=처리량 우선(논블로킹)")

    assert consumed == N_MESSAGES, f"소비 {consumed} != 생산 {N_MESSAGES}"
    assert committed.offset == high, f"커밋 오프셋 {committed.offset} != high watermark {high}"
    print(f"🔎 [검증] consumed({consumed})==produced({N_MESSAGES}) & committed({committed.offset})==HWM({high}) ✔")


def main():
    run()
    print("\n🎉 Level 2 - 01 실습 완료!")


if __name__ == "__main__":
    main()
