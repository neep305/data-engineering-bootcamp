# 📂 Week 18: Kafka Hands-on & Python Integration

---

## 1. 🎯 학습 목표
* Python의 고성능 Kafka 라이브러리인 `confluent-kafka`를 사용하여 비동기 Producer와 Consumer를 구현합니다.
* 자동 커밋(`enable.auto.commit=True`)의 위험성을 이해하고, 데이터 유실 및 중복을 방지하는 수동 오프셋 커밋(Manual Offset Commit)을 구현합니다.
* Kafka UI(또는 AKHQ) 모니터링 도구를 연동하여 Consumer Lag 및 파티션 상태를 모니터링합니다.

---

## 2. 📖 핵심 개념 요약

### 1) Delivery Guarantees (전송 보장 방식)
* **At-most-once:** 메시지를 받자마자 커밋 (유실 가능, 중복 없음).
* **At-least-once (가장 일반적):** 비즈니스 로직 처리 완료 후 수동 커밋 (유실 없음, 중복 가능 -> 다운스트림에서 멱등성 처리 필요).
* **Exactly-once (EOS):** Kafka 트랜잭션 API 및 Checkpointing 활용.

---

## 3. 💻 실전 예시 코드

### [프로덕션급 Python Consumer with Manual Sync Commit]
```python
import json
import logging
from confluent_kafka import Consumer, KafkaError, KafkaException

logging.basicConfig(level=logging.INFO)

conf = {
    'bootstrap.servers': 'localhost:9092',
    'group.id': 'order_fulfillment_service',
    'auto.offset.reset': 'earliest',
    'enable.auto.commit': False,  # 데이터 유실/중복 방지를 위해 수동 커밋
    'session.timeout.ms': 45000,
    'max.poll.interval.ms': 300000
}

consumer = Consumer(conf)
consumer.subscribe(['e_commerce_orders'])

try:
    while True:
        msg = consumer.poll(timeout=1.0)
        
        if msg is None:
            continue
        if msg.error():
            if msg.error().code() == KafkaError._PARTITION_EOF:
                continue
            else:
                logging.error(f"Kafka Consumer Error: {msg.error()}")
                raise KafkaException(msg.error())

        # 1. 메시지 파싱
        key = msg.key().decode('utf-8') if msg.key() else None
        value = json.loads(msg.value().decode('utf-8'))
        
        # 2. 비즈니스 로직 처리 (예: DB 적재 또는 결제 승인)
        logging.info(f"Processing Order [Key={key}]: ID={value.get('order_id')}, Amount={value.get('amount')}")
        
        # 3. 처리가 완벽히 끝난 후 수동 동기 커밋 (At-Least-Once 보장)
        consumer.commit(message=msg, asynchronous=False)

except KeyboardInterrupt:
    logging.info("Stopping consumer gracefully...")
finally:
    consumer.close()
```

---

## 4. 🛠️ 실습 과제
1. 가상 주문 이벤트를 초당 50건씩 발행하는 비동기 Python Producer를 작성하세요.
2. 위 수동 커밋 Consumer를 실행한 상태에서 중간에 프로세스를 강제 종료(`kill -9`)한 후 재시작했을 때, 메시지 유실이나 중복 처리 여부를 확인하세요.

---

## 5. 🎯 기술 면접 & 실무 Q&A
* **Q: Consumer Lag(컨슈머 랙)이란 무엇이며, Lag이 지속적으로 증가할 때의 원인과 해결책은?**
  * **A:** Consumer Lag은 토픽의 최신 오프셋(Log End Offset)과 컨슈머가 현재 처리/커밋한 오프셋의 차이(지연된 메시지 수)입니다. Lag 증가는 컨슈머의 처리 속도가 프로듀서의 유입 속도를 따라가지 못함을 의미합니다. 해결을 위해 1) 컨슈머의 I/O 병목(DB 쿼리 등)을 배치 튜닝하거나, 2) 파티션 개수와 컨슈머 개수를 동시에 증설하여 병렬 처리량을 늘려야 합니다.
