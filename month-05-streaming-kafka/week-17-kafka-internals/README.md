# 📂 Week 17: Apache Kafka 분산 아키텍처 및 내부 원리 (Kafka Internals & KRaft)

> **💡 학습 가이드**  
> 대규모 실시간 이벤트 스트리밍의 표준인 **Apache Kafka**의 분산 클러스터 내부 구조, Leader-Follower ISR 복제 메커니즘, 3대 메시지 전달 보장 수준(Semantics), 컨슈머 그룹 협력적 리밸런스(Cooperative Rebalance) 및 Confluent Schema Registry를 마스터합니다.  
> 본 가이드는 **토픽/파티션/ISR 모델(Level 1)**부터 **Zero Data Loss 프로듀서 & 압축 코덱(Level 2)**, **Cooperative Sticky Rebalance(Level 3)**, **Schema Registry Avro Wire Format(Level 4)**까지 단계별로 체계화되어 있습니다.  
> **모든 레벨에는 실제 동작하는 독립 실행형 파이썬 스크립트 및 통합 검증 러너가 제공됩니다.**

---

## 🗺️ 학습 로드맵 & 실습 구성

```
[Level 1: 토픽/파티션 분산 & 전달 보장 (Topic & ISR Basics)]
  ├─ 01_topic_partition_isr_model.py    👉 파티션 분산 배치 및 Leader-ISR 복제본 모델
  ├─ 02_offset_commit_semantics.py      👉 At-Least-Once vs Exactly-Once 전달 보장
  └─ 03_kafka_cluster_runner.py          👉 Level 1 통합 실행 러너

[Level 2: 무유실 프로듀서 & 압축 (Reliability & Compression)]
  ├─ 01_producer_reliability_config.py  👉 acks=all 및 min.insync.replicas=2 무유실 설정
  ├─ 02_compression_snappy_gzip.py       👉 Snappy vs Zstd vs Gzip 처리량 및 압축률 비교
  └─ 03_reliability_runner.py            👉 Level 2 통합 실행 러너

[Level 3: 컨슈머 그룹 & 무중단 리밸런스 (Consumer Rebalance)]
  ├─ 01_consumer_group_rebalance.py     👉 Eager vs Cooperative Sticky 무중단 리밸런스
  ├─ 02_partition_assignor_strategy.py  👉 RoundRobin vs RangeAssignor 파티션 할당
  └─ 03_rebalance_runner.py              👉 Level 3 통합 실행 러너

[Level 4: 스키마 레지스트리 & Avro 직렬화 (Schema Registry)]
  ├─ 01_avro_schema_evolution.json      👉 하위 호환성(Backward Compatibility) Avro 스키마
  ├─ 02_schema_registry_serializer.py   👉 Magic Byte + Schema ID 4바이트 Wire Format 패킹
  └─ 03_kafka_core_master_runner.py     👉 Week 17 전체 실습 마스터 검증 러너
```

---

## 🟢 Level 1: 토픽/파티션 분산 & 전달 보장
* 📄 [01_topic_partition_isr_model.py](./level-01-topic-partitions/01_topic_partition_isr_model.py)
* 📄 [02_offset_commit_semantics.py](./level-01-topic-partitions/02_offset_commit_semantics.py)
* 🚀 **실행 러너:** `python level-01-topic-partitions/03_kafka_cluster_runner.py`

---

## 🟡 Level 2: 무유실 프로듀서 & 압축
* 📄 [01_producer_reliability_config.py](./level-02-reliability-compression/01_producer_reliability_config.py)
* 📄 [02_compression_snappy_gzip.py](./level-02-reliability-compression/02_compression_snappy_gzip.py)
* 🚀 **실행 러너:** `python level-02-reliability-compression/03_reliability_runner.py`

---

## 🟠 Level 3: 컨슈머 그룹 & 무중단 리밸런스
* 📄 [01_consumer_group_rebalance.py](./level-03-consumer-rebalance/01_consumer_group_rebalance.py)
* 📄 [02_partition_assignor_strategy.py](./level-03-consumer-rebalance/02_partition_assignor_strategy.py)
* 🚀 **실행 러너:** `python level-03-consumer-rebalance/03_rebalance_runner.py`

---

## 🔴 Level 4: 스키마 레지스트리 & Avro 직렬화
* 📄 [01_avro_schema_evolution.json](./level-04-schema-registry-avro/01_avro_schema_evolution.json)
* 📄 [02_schema_registry_serializer.py](./level-04-schema-registry-avro/02_schema_registry_serializer.py)
* 📄 [03_kafka_core_master_runner.py](./level-04-schema-registry-avro/03_kafka_core_master_runner.py)
* 🚀 **통합 실행:** `python level-04-schema-registry-avro/03_kafka_core_master_runner.py`

---

## 🛠️ 실습 과제

1. **[Level 1 과제]** [01_topic_partition_isr_model.py](./level-01-topic-partitions/01_topic_partition_isr_model.py)에서 브로커 1대가 다운되었을 때 남은 ISR 목록이 어떻게 축소되는지 시뮬레이션 함수를 작성하세요.
2. **[Level 2 과제]** [01_producer_reliability_config.py](./level-02-reliability-compression/01_producer_reliability_config.py)에서 `min.insync.replicas=3`이고 `replication.factor=3`일 때 브로커 1대만 다운되어도 프로듀서 쓰기 요청이 `NotEnoughReplicasException`으로 거부되는 이유를 설명하세요.
3. **[Level 3 과제]** [02_partition_assignor_strategy.py](./level-03-consumer-rebalance/02_partition_assignor_strategy.py)에서 파티션 수가 7개이고 컨슈머가 3대일 때 각 컨슈머에게 몇 개씩 할당되는지 확인하세요.
4. **[Level 4 과제]** [02_schema_registry_serializer.py](./level-04-schema-registry-avro/02_schema_registry_serializer.py)의 Magic Byte(0x00)가 Confluent 생태계에서 왜 필수적인지 와이어 포맷 관점에서 서술하세요.

---

## 🎯 기술 면접 & 실무 Q&A

* **Q: Kafka에서 `acks=all`과 `min.insync.replicas=2`를 함께 설정해야 진정한 무유실(Zero Data Loss)이 보장되는 이유는?**
  * **A:** 프로듀서에 `acks=all`만 지정하고 브로커의 `min.insync.replicas`가 기본값인 `1`로 남아있다면, 만약 Follower들이 모두 죽고 Leader 1대만 살아있는 비정상 상태에서도 Leader가 혼자 ACK를 반환합니다. 이때 Leader 브로커마저 다운되면 데이터가 영구 유실됩니다. 반면 `min.insync.replicas=2`를 함께 설정하면 **Leader 외에 최소 1대 이상의 Follower ISR이 동기화 기록을 마쳐야만 성공 ACK를 반환**하므로 어떤 단일 노드 장애에도 데이터 유실이 100% 방지됩니다.
