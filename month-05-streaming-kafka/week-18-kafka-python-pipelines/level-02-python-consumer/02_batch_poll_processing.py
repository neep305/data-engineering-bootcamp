#!/usr/bin/env python3
"""
Week 18 - Level 2 - 실습 02: 배치 폴링(consume) 기반 마이크로 배치 I/O 최적화

consumer.consume(num_messages=500, timeout=1.0) 로 메시지를 마이크로 배치 단위로 끌어와
배치 전체를 한 단위로 처리(벌크 I/O)하고 배치마다 1회만 커밋한다.
단건 poll() 대비 시스템 콜/커밋 횟수를 줄여 처리량을 끌어올린다.
"""
import json
import time

from confluent_kafka import Producer, Consumer, TopicPartition, KafkaException, KafkaError
from confluent_kafka.admin import AdminClient, NewTopic

BROKER = "localhost:9092"
TOPIC = "w18.orders-batch"
GROUP = "w18-batch-poll-group"
N_MESSAGES = 2000
BATCH_SIZE = 500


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


def seed(n):
    p = Producer({"bootstrap.servers": BROKER})
    for i in range(1, n + 1):
        p.produce(TOPIC, value=json.dumps({"id": i, "data": f"payload_{i}"}).encode())
    p.flush(20)


def run():
    print("=" * 75)
    print(f"🚀 [Batch Poll Processing] consume(num_messages={BATCH_SIZE}) 마이크로 배치 소비")
    print("=" * 75)

    recreate_topic(TOPIC)
    seed(N_MESSAGES)
    print(f"📌 시드 완료: {N_MESSAGES}건 -> {TOPIC}")

    consumer = Consumer({
        "bootstrap.servers": BROKER,
        "group.id": GROUP,
        "enable.auto.commit": False,
        "auto.offset.reset": "earliest",
    })
    consumer.subscribe([TOPIC])

    total = 0
    batches = 0
    idle = 0
    t0 = time.perf_counter()
    try:
        while total < N_MESSAGES and idle < 15:
            msgs = consumer.consume(num_messages=BATCH_SIZE, timeout=1.0)
            if not msgs:
                idle += 1
                continue
            idle = 0
            # 배치를 하나의 단위로 벌크 처리 (executemany / bulk insert 대체)
            for m in msgs:
                if m.error():
                    raise KafkaException(m.error())
                json.loads(m.value())
            total += len(msgs)
            batches += 1
            # 배치 전체 처리 후 마지막 오프셋만 1회 커밋
            consumer.commit(asynchronous=False)
            print(f"  📦 [Batch #{batches}] {len(msgs)}건 벌크 처리 후 오프셋 1회 커밋 (누적 {total})")

        low, high = consumer.get_watermark_offsets(TopicPartition(TOPIC, 0), timeout=10)
    finally:
        consumer.close()

    elapsed = time.perf_counter() - t0
    print("-" * 75)
    print(f"✅ 총 {total}건을 {batches}개 마이크로 배치로 소비 ({elapsed:.2f}s)")
    print("💡 단건 poll(): 메시지마다 1회 vs consume(): 배치당 1회 ➔ 커밋/시스템콜 급감")

    assert total == N_MESSAGES, f"배치 합계 {total} != 생산 {N_MESSAGES}"
    assert total == high, f"소비 {total} != high watermark {high}"
    print(f"🔎 [검증] 배치 합계({total}) == produced({N_MESSAGES}) == HWM({high}) ✔")


def main():
    run()
    print("\n🎉 Level 2 - 02 실습 완료!")


if __name__ == "__main__":
    main()
