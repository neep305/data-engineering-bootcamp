#!/usr/bin/env python3
"""
Week 18 - Level 3 - 실습 02: Read-Process-Write Exactly-Once 트랜잭션

실제 Kafka 트랜잭션 API로 Read-Process-Write 를 원자적으로 수행한다.
  1) transactional.id 로 프로듀서를 열고 init_transactions()
  2) 입력 토픽을 컨슘(enable.auto.commit=False)
  3) begin_transaction() -> 출력 토픽에 produce -> send_offsets_to_transaction(입력 오프셋)
     -> commit_transaction()  (출력 기록 + 입력 오프셋 커밋이 All-or-Nothing)
  4) 처리 오류를 흉내내 abort_transaction() 도 시연 (해당 레코드는 버려짐)
마지막에 isolation.level=read_committed 컨슈머로 커밋된 출력만 보이는지 검증한다.
"""
import json
import time

from confluent_kafka import (Producer, Consumer, TopicPartition,
                             KafkaException, KafkaError)
from confluent_kafka.admin import AdminClient, NewTopic

BROKER = "localhost:9092"
IN_TOPIC = "w18.txn-input"
OUT_TOPIC = "w18.txn-output"
TXN_ID = "w18-txn-1"
APP_GROUP = "w18-txn-app"
VERIFY_GROUP = "w18-txn-verify"
N_INPUT = 10
COMMIT_N = 6   # 앞 6건은 커밋, 뒤 4건은 abort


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


def seed_input(n):
    p = Producer({"bootstrap.servers": BROKER})
    for i in range(1, n + 1):
        p.produce(IN_TOPIC, key=f"in{i}".encode(),
                  value=json.dumps({"id": i, "raw": i * 7}).encode())
    p.flush(20)


def consume_n(consumer, n, max_idle=15):
    out = []
    idle = 0
    while len(out) < n and idle < max_idle:
        msgs = consumer.consume(num_messages=n - len(out), timeout=1.0)
        if not msgs:
            idle += 1
            continue
        idle = 0
        for m in msgs:
            if m.error():
                raise KafkaException(m.error())
            out.append(m)
    return out


def run():
    print("=" * 75)
    print("🚀 [Kafka Transactions] Read-Process-Write Exactly-Once 트랜잭션")
    print("=" * 75)

    recreate_topic(IN_TOPIC)
    recreate_topic(OUT_TOPIC)
    seed_input(N_INPUT)
    print(f"📌 입력 시드: {N_INPUT}건 -> {IN_TOPIC}")

    producer = Producer({
        "bootstrap.servers": BROKER,
        "transactional.id": TXN_ID,
        "enable.idempotence": True,
    })
    print(f"⏳ init_transactions() (transactional.id={TXN_ID}) ...")
    producer.init_transactions(30)
    print("✅ 트랜잭션 코디네이터 등록 완료")

    consumer = Consumer({
        "bootstrap.servers": BROKER,
        "group.id": APP_GROUP,
        "enable.auto.commit": False,
        "auto.offset.reset": "earliest",
    })
    consumer.subscribe([IN_TOPIC])

    # ---- 트랜잭션 A: 앞 COMMIT_N 건 처리 후 commit ----
    batch_a = consume_n(consumer, COMMIT_N)
    producer.begin_transaction()
    for m in batch_a:
        rec = json.loads(m.value())
        producer.produce(OUT_TOPIC, key=m.key(),
                         value=json.dumps({"id": rec["id"], "processed": rec["raw"] * 2}).encode())
    producer.send_offsets_to_transaction(
        consumer.position(consumer.assignment()), consumer.consumer_group_metadata())
    producer.commit_transaction(30)
    print(f"✅ [TXN A COMMIT] {len(batch_a)}건 출력 기록 + 입력 오프셋 원자적 커밋")

    # ---- 트랜잭션 B: 뒤 나머지 건 처리 중 오류 -> abort ----
    batch_b = consume_n(consumer, N_INPUT - COMMIT_N)
    aborted_ids = []
    producer.begin_transaction()
    try:
        for m in batch_b:
            rec = json.loads(m.value())
            aborted_ids.append(rec["id"])
            producer.produce(OUT_TOPIC, key=m.key(),
                             value=json.dumps({"id": rec["id"], "processed": rec["raw"] * 2}).encode())
        # 처리 도중 장애 발생을 흉내
        raise RuntimeError("다운스트림 처리 실패 시뮬레이션")
    except RuntimeError as e:
        producer.abort_transaction(30)
        print(f"⚠️ [TXN B ABORT] 오류({e}) ➔ {len(batch_b)}건 롤백 (출력/오프셋 모두 폐기)")
    finally:
        consumer.close()

    # ---- 검증: read_committed 컨슈머로 출력 토픽 조회 ----
    verifier = Consumer({
        "bootstrap.servers": BROKER,
        "group.id": VERIFY_GROUP,
        "enable.auto.commit": False,
        "auto.offset.reset": "earliest",
        "isolation.level": "read_committed",
    })
    verifier.subscribe([OUT_TOPIC])
    visible_ids = []
    idle = 0
    try:
        while idle < 15:
            msgs = verifier.consume(num_messages=100, timeout=1.0)
            if not msgs:
                idle += 1
                continue
            idle = 0
            for m in msgs:
                if m.error():
                    raise KafkaException(m.error())
                visible_ids.append(json.loads(m.value())["id"])
    finally:
        verifier.close()

    print("-" * 75)
    print(f"✅ read_committed 컨슈머가 본 출력: {len(visible_ids)}건 (ids={sorted(visible_ids)})")
    print(f"   커밋된 입력 {COMMIT_N}건만 보이고 abort된 ids={aborted_ids} 는 숨겨짐")
    print("💡 read_committed 는 커밋된 트랜잭션 메시지만 읽고 미커밋/abort는 스킵")

    assert len(visible_ids) == COMMIT_N, f"출력 {len(visible_ids)} != 커밋 입력 {COMMIT_N}"
    assert not (set(aborted_ids) & set(visible_ids)), "abort된 레코드가 보임!"
    print(f"🔎 [검증] output({len(visible_ids)})==committed_input({COMMIT_N}) & abort 레코드 불가시 ✔")


def main():
    run()
    print("\n🎉 Level 3 - 02 실습 완료!")


if __name__ == "__main__":
    main()
