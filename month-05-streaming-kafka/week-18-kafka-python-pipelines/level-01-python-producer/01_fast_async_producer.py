#!/usr/bin/env python3
"""
Week 18 - Level 1 - 실습 01: Python 비동기 Kafka Producer 및 배치 플러시(Flush)

실제 confluent-kafka Producer로 localhost:9092 브로커에 JSON 메시지를 비동기 발송한다.
linger.ms / batch.size 로 배치를 묶고, produce()는 논블로킹으로 큐에 적재만 하며
delivery callback(on_delivery)이 브로커 ACK를 비동기로 수신한다.
"""
import json
import time

from confluent_kafka import Producer, KafkaException, KafkaError
from confluent_kafka.admin import AdminClient, NewTopic

BROKER = "localhost:9092"
TOPIC = "w18.events"
N_MESSAGES = 10000


def ensure_topics(names, num_partitions=1):
    """토픽을 멱등하게 생성한다 (이미 존재하면 무시). 단일 브로커 ➔ replication_factor=1."""
    admin = AdminClient({"bootstrap.servers": BROKER})
    futures = admin.create_topics(
        [NewTopic(n, num_partitions=num_partitions, replication_factor=1) for n in names]
    )
    for name, f in futures.items():
        try:
            f.result()
            print(f"  🆕 [토픽 생성] {name}")
        except KafkaException as e:
            if e.args[0].code() == KafkaError.TOPIC_ALREADY_EXISTS:
                print(f"  ♻️  [토픽 재사용] {name} (이미 존재)")
            else:
                raise


def run():
    print("=" * 75)
    print("🚀 [Python Kafka Producer] 고성능 비동기 메시지 발송 및 Flush")
    print("=" * 75)

    ensure_topics([TOPIC])

    conf = {
        "bootstrap.servers": BROKER,
        "client.id": "w18-fast-payment-producer",
        "linger.ms": 20,          # 20ms 동안 메시지를 모아 배치 전송
        "batch.size": 32768,      # 배치당 최대 32KB
        "compression.type": "lz4",
        "acks": "1",
    }
    producer = Producer(conf)
    print("📌 배치 설정: linger.ms=20, batch.size=32768, compression=lz4")

    # 클로저/리스트로 delivery 결과를 집계 (콜백은 별도 스레드에서 호출됨)
    stats = {"ok": 0, "err": 0}

    def delivery_report(err, msg):
        if err is not None:
            stats["err"] += 1
        else:
            stats["ok"] += 1

    print(f"⏳ {N_MESSAGES:,}건 비동기 produce() 시작...")
    t0 = time.perf_counter()

    for i in range(1, N_MESSAGES + 1):
        payload = json.dumps({"order_id": f"ORD-{i}", "amount": i * 100}).encode("utf-8")
        while True:
            try:
                producer.produce(TOPIC, key=f"user_{i % 100}".encode(), value=payload,
                                 on_delivery=delivery_report)
                break
            except BufferError:
                # 로컬 큐가 가득 차면 콜백을 처리하며 잠시 대기 후 재시도
                producer.poll(0.1)
        producer.poll(0)  # 배경 큐/콜백 서비스

    # 남은 메시지를 브로커로 전송하고 모든 ACK 대기
    remaining = producer.flush(30)
    elapsed = time.perf_counter() - t0

    if remaining > 0:
        print(f"⚠️ flush 타임아웃: {remaining}건 미전송 잔여")

    throughput = stats["ok"] / elapsed if elapsed > 0 else 0
    print("-" * 75)
    print(f"✅ 발송 성공(ACK): {stats['ok']:,}건 / 실패: {stats['err']:,}건")
    print(f"⚡ 소요 시간: {elapsed:.2f}s ➔ 처리량 {throughput:,.0f} msg/sec")
    print("💡 produce()는 논블로킹으로 큐에 적재만 하고, ACK는 콜백으로 비동기 수신")

    assert stats["ok"] == N_MESSAGES, f"발송 성공 {stats['ok']} != 생산 {N_MESSAGES}"
    assert stats["err"] == 0, f"발송 실패 {stats['err']}건 발생"
    print(f"🔎 [검증] delivered({stats['ok']}) == produced({N_MESSAGES}) ✔")


def main():
    run()
    print("\n🎉 Level 1 - 01 실습 완료!")


if __name__ == "__main__":
    main()
