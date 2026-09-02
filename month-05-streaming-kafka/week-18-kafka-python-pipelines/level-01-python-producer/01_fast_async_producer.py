#!/usr/bin/env python3
"""
Week 18 - Level 1 - 실습 01: Python 비동기 Kafka Producer 및 배치 플러시(Flush)
"""
import json
import time

class MockKafkaProducer:
    def __init__(self, config: dict):
        self.config = config
        self.buffer = []

    def produce(self, topic: str, key: str, value: bytes, on_delivery=None):
        msg = {"topic": topic, "key": key, "value": value, "timestamp": time.time()}
        self.buffer.append((msg, on_delivery))

    def flush(self, timeout: float = 5.0) -> int:
        count = len(self.buffer)
        for msg, callback in self.buffer:
            if callback:
                callback(None, msg)
        self.buffer.clear()
        return count

def main():
    print("=" * 75)
    print("🚀 [Python Kafka Producer] 고성능 비동기 메시지 발송 및 Flush")
    print("=" * 75)

    conf = {
        "bootstrap.servers": "localhost:9092",
        "client.id": "fast-payment-producer",
        "compression.type": "snappy",
        "linger.ms": 20,
        "batch.size": 32768
    }

    producer = MockKafkaProducer(conf)
    topic = "orders-stream"

    def delivery_report(err, msg):
        if err:
            print(f"❌ [발송 실패]: {err}")
        else:
            print(f"  📤 [ACK 도착] Topic: {msg['topic']}, Key: {msg['key']}")

    for i in range(1, 4):
        payload = json.dumps({"order_id": f"ORD-{i}", "amount": i * 30000}).encode("utf-8")
        producer.produce(topic, key=f"user_{i}", value=payload, on_delivery=delivery_report)

    flushed_count = producer.flush()
    print(f"\n✅ {flushed_count}건의 메시지 플러시 및 브로커 ACK 수신 완료")
    print("🎉 Level 1 - 01 실습 완료!")

if __name__ == "__main__":
    main()
