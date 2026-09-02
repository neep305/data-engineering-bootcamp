#!/usr/bin/env python3
"""
Week 18 - Level 2 - 실습 01: Python Kafka Consumer 수동 오프셋 커밋 (Manual Commit)
"""
import json

class MockKafkaConsumer:
    def __init__(self, conf: dict):
        self.conf = conf
        self.current_offset = 100
        self.committed_offset = 100

    def poll(self, timeout: float = 1.0):
        self.current_offset += 1
        return {"offset": self.current_offset, "value": json.dumps({"event_id": f"EVT-{self.current_offset}"})}

    def commit(self, asynchronous: bool = False):
        self.committed_offset = self.current_offset
        mode = "비동기(Async)" if asynchronous else "동기(Sync)"
        print(f"📌 [Manual Commit] {mode} 커밋 완료 ➔ Offset: {self.committed_offset}")

def main():
    print("=" * 75)
    print("🚀 [Python Consumer] At-Least-Once 보장을 위한 수동 오프셋 커밋")
    print("=" * 75)

    conf = {
        "bootstrap.servers": "localhost:9092",
        "group.id": "dw-sync-group",
        "enable.auto.commit": False,  # 자동 커밋 비활성화 필수!
        "auto.offset.reset": "earliest"
    }

    consumer = MockKafkaConsumer(conf)
    
    # 메시지 소비 및 비즈니스 처리 후 커밋 패턴
    msg = consumer.poll()
    print(f"📥 [메시지 수신]: {msg['value']} (Offset: {msg['offset']})")
    print("⚙️ [비즈니스 처리] 데이터베이스 UPSERT 성공...")
    consumer.commit(asynchronous=False)

    print("\n🎉 Level 2 - 01 실습 완료!")

if __name__ == "__main__":
    main()
