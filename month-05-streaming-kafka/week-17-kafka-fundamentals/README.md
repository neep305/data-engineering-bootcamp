# 📂 Week 17: Apache Kafka Fundamentals

---

## 1. 🎯 학습 목표
* 이벤트 주도 아키텍처(Event-Driven Architecture)와 Pub/Sub 메시징 모델을 이해합니다.
* Apache Kafka의 핵심 구성 요소(Broker, Topic, Partition, Segment, Zookeeper/KRaft)의 구조를 파악합니다.
* Producer 파티셔닝 전략(Round-Robin vs Key-Hash), Consumer Group의 수평 확장 및 Rebalance 메커니즘을 마스터합니다.

---

## 2. 📖 핵심 개념 요약

### 1) Topic & Partition
* 토픽은 여러 개의 물리적 파티션(Partition)으로 나뉘며, 각 파티션은 추가만 가능한(Append-only) 순차 로그 파일(Commit Log)입니다.
* 메시지의 처리 순서는 **동일 파티션 내부에서만 엄격히 보장**됩니다.

### 2) Consumer Group & Rebalance
* 동일한 Consumer Group 내의 각 Consumer는 서로 다른 파티션을 1:1로 독점 할당받아 병렬 처리합니다.
* Consumer가 추가/제거되거나 장애가 발생하면 파티션을 재할당하는 리밸런스(Rebalance)가 발생합니다.

---

## 3. 💻 핵심 아키텍처 다이어그램

```
[ Producer ] ──(Key="ORDER_99")──► [ Topic: orders ]
                                       ├── [ Partition 0 ] ──► Consumer 1 (Group A)
                                       ├── [ Partition 1 ] ──► Consumer 2 (Group A)
                                       └── [ Partition 2 ] ──► Consumer 3 (Group A)
```

---

## 4. 🛠️ 실습 과제
1. Docker Compose를 활용하여 Zookeeper 없이 동작하는 Kafka KRaft 단일/다중 브로커 클러스터를 띄우세요.
2. Kafka CLI(`kafka-topics.sh`, `kafka-console-producer.sh`, `kafka-console-consumer.sh`)를 사용하여 3개 파티션을 가진 토픽을 생성하고, 메시지 키 유무에 따른 파티션 적재 차이를 관찰하세요.

---

## 5. 🎯 기술 면접 & 실무 Q&A
* **Q: Kafka에서 메시지의 순서 보장(Ordering Guarantee)을 실현하기 위한 필수 조건은 무엇인가요?**
  * **A:** Kafka는 전체 토픽 단위가 아닌 **단일 파티션 단위**에서만 순서를 보장합니다. 따라서 순서 보장이 필요한 연관 이벤트들(예: 특정 고객 ID의 주문/결제/배송 이벤트)은 반드시 동일한 **Message Key**를 지정하여 발행해야 하며, Producer 설정 시 `max.in.flight.requests.per.connection=1` (또는 멱등성 프로듀서 활성화)을 설정하여 네트워크 재전송 시에도 순서가 뒤바뀌지 않도록 해야 합니다.
