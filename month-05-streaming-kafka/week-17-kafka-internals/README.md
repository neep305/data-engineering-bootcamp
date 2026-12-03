# 📂 Week 17: Apache Kafka 분산 아키텍처 및 내부 원리 (Kafka Internals & KRaft)

> **💡 학습 가이드**  
> 대규모 실시간 이벤트 스트리밍의 표준인 **Apache Kafka**의 분산 클러스터 내부 구조, Leader-Follower ISR 복제 메커니즘, 3대 메시지 전달 보장 수준(Semantics), 컨슈머 그룹 협력적 리밸런스(Cooperative Rebalance) 및 Confluent Schema Registry를 마스터합니다.  
> 본 가이드는 **토픽/파티션/ISR 모델(Level 1)**부터 **Zero Data Loss 프로듀서 & 압축 코덱(Level 2)**, **Cooperative Sticky Rebalance(Level 3)**, **Schema Registry Avro Wire Format(Level 4)**까지 단계별로 체계화되어 있습니다.  
> **모든 레벨은 실제 Apache Kafka 브로커(`confluent-kafka` 클라이언트)에 대해 동작하는 독립 실행형 파이썬 스크립트 및 통합 검증 러너로 구성되어 있습니다.**

---

## ⚙️ 실행 환경 준비 (실습 전 필수)

본 주차의 모든 스크립트는 **실제 Kafka 브로커**를 대상으로 동작합니다. 스크립트를 실행하기 전에 반드시 아래 순서를 따르세요.

```bash
# 1) 이 디렉터리에서 단일 브로커 Kafka(KRaft) 컨테이너 기동
docker compose up -d

# 2) 파이썬 클라이언트 라이브러리 설치
pip install -r requirements.txt

# 3) 브로커 연결 확인 (브로커 메타데이터가 출력되면 정상)
python3 -c "from confluent_kafka.admin import AdminClient; print(AdminClient({'bootstrap.servers':'localhost:9092'}).list_topics(timeout=5).brokers)"
```

> **의존성:** `confluent-kafka==2.5.3`, `fastavro==1.9.7` (`requirements.txt` 참고)
> 모든 토픽은 `w17.` 접두사, 모든 컨슈머 그룹은 `w17-` 접두사를 사용하여 다른 주차와 충돌하지 않습니다. 각 스크립트는 실행 시 자신의 토픽을 정리/재생성하여 항상 깨끗한 상태에서 시작합니다.

### ⚠️ 단일 브로커 랩 환경 안내

본 실습은 학습 편의를 위한 **단일 브로커(single-broker) 랩** 이므로 모든 토픽의 `replication.factor` 는 **1** 입니다.

* 따라서 각 파티션의 `leader=1`, `ISR=[1]` 로 표시됩니다.
* **프로덕션에서는 `replication.factor=3`, `min.insync.replicas=2`** 로 구성하여 브로커 1대 장애에도 무유실을 보장합니다.
* Level 2-01 은 이 제약을 역이용합니다: `min.insync.replicas=2` + RF=1 토픽에 `acks=all` 로 생산하면 동기화 복제본이 부족하여 **실제 `NOT_ENOUGH_REPLICAS` 에러**가 발생하며, 이것이 곧 무유실 방어선(acks=all + min.insync.replicas)이 동작하는 증거입니다.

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

> 📝 **Schema Registry 관련 안내:** 본 레벨은 라이브 Confluent Schema Registry 없이 **`fastavro` 로 실제 Avro 바이너리 직렬화**를 수행하고, Confluent 표준 Wire Format(`[Magic Byte 0x00][4-byte Schema ID][Avro payload]`)을 직접 조립하여 실제 Kafka 토픽에 생산/소비/복원합니다. 프로덕션에서는 Schema Registry 가 스키마를 등록/버전관리하고 4바이트 Schema ID 를 발급하는 단계가 추가됩니다.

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
