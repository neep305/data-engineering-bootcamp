# 📂 Week 18: Python 기반 고성능 Kafka 파이프라인 구축 (Kafka with Python)

> **💡 학습 가이드**  
> 파이썬 실시간 데이터 엔지니어링의 표준인 **confluent-kafka** 라이브러리를 활용하여, 비동기 프로듀서, 수동 오프셋 커밋 컨슈머, 멱등성 트랜잭션 및 독약 메시지 격리를 위한 **Dead Letter Queue (DLQ)** 아키텍처를 마스터합니다.  
> 본 가이드는 **비동기 프로듀서 & Delivery Report(Level 1)**부터 **수동 커밋 & 마이크로 배치 폴링(Level 2)**, **멱등성 & 트랜잭션 Read-Process-Write(Level 3)**, **DLQ 독약 메시지 방어 & 지수 백오프 큐(Level 4)**까지 단계별로 체계화되어 있습니다.  
> **모든 레벨에는 실제 동작하는 독립 실행형 파이썬 스크립트 및 통합 검증 러너가 제공됩니다.**
> 모든 실습은 **로컬 Kafka 브로커(localhost:9092)에 직접 붙어 실제 produce/consume/트랜잭션**을 수행합니다.

---

## ⚙️ 환경 준비 (Setup)

> ⚠️ **단일 브로커 랩 안내**
> 본 주차는 학습용 **단일 브로커(KRaft) 랩** 환경입니다. 브로커가 1대이므로 모든 토픽은
> `replication.factor=1` 로 생성되며, Level 3 의 Exactly-Once 트랜잭션이 단일 브로커에서
> 동작하도록 `KAFKA_TRANSACTION_STATE_LOG_MIN_ISR=1` /
> `KAFKA_TRANSACTION_STATE_LOG_REPLICATION_FACTOR=1` 이 설정되어 있습니다.
> 실습이 사용하는 모든 토픽/컨슈머 그룹은 `w18.` / `w18-` 접두어를 사용합니다.

```bash
# 1) 이 디렉터리에서 단일 브로커 Kafka(KRaft) 기동
docker compose up -d

# 2) 파이썬 클라이언트 설치 (confluent-kafka)
pip install -r requirements.txt

# 3) 브로커 연결 확인
python3 -c "from confluent_kafka.admin import AdminClient; print(AdminClient({'bootstrap.servers':'localhost:9092'}).list_topics(timeout=5).brokers)"

# 4) 전체 실습 통합 실행
python3 level-04-dlq-poison-pill/03_python_kafka_master_runner.py

# (실습 종료 후 정리)
docker compose down
```

---

## 🗺️ 학습 로드맵 & 실습 구성

```
[Level 1: 고성능 비동기 프로듀서 (Fast Async Producer)]
  ├─ 01_fast_async_producer.py       👉 비동기 produce(), linger.ms 배치 및 flush()
  ├─ 02_delivery_callback_error.py   👉 on_delivery 콜백 에러 로깅 및 장애 감지
  └─ 03_producer_runner.py           👉 Level 1 통합 실행 러너

[Level 2: 컨슈머 & 수동 오프셋 커밋 (Consumer & Manual Commit)]
  ├─ 01_manual_commit_sync_async.py  👉 enable.auto.commit=false 및 비즈니스 후 수동 커밋
  ├─ 02_batch_poll_processing.py     👉 consume(num_messages) 기반 마이크로 배치 I/O 최적화
  └─ 03_consumer_runner.py           👉 Level 2 통합 실행 러너

[Level 3: 멱등성 & 트랜잭션 (Idempotence & Transactions)]
  ├─ 01_idempotent_producer_internals.py 👉 PID & Sequence Number 기반 브로커 중복 제거
  ├─ 02_transactional_produce_consume.py 👉 Read-Process-Write Exactly-Once 트랜잭션
  └─ 03_transaction_runner.py        👉 Level 3 통합 실행 러너

[Level 4: DLQ & 재시도 큐 패턴 (DLQ & Retry Queues)]
  ├─ 01_dlq_poison_pill_handler.py   👉 비정상/파싱 실패 메시지 DLQ 토픽 우회 격리
  ├─ 02_retry_backoff_queue.py       👉 지수 백오프(5s, 30s) 재시도 토픽 계층 구조
  └─ 03_python_kafka_master_runner.py👉 Week 18 전체 실습 마스터 검증 러너
```

---

## 🟢 Level 1: 고성능 비동기 프로듀서
* 📄 [01_fast_async_producer.py](./level-01-python-producer/01_fast_async_producer.py)
* 📄 [02_delivery_callback_error.py](./level-01-python-producer/02_delivery_callback_error.py)
* 🚀 **실행 러너:** `python level-01-python-producer/03_producer_runner.py`

---

## 🟡 Level 2: 컨슈머 & 수동 오프셋 커밋
* 📄 [01_manual_commit_sync_async.py](./level-02-python-consumer/01_manual_commit_sync_async.py)
* 📄 [02_batch_poll_processing.py](./level-02-python-consumer/02_batch_poll_processing.py)
* 🚀 **실행 러너:** `python level-02-python-consumer/03_consumer_runner.py`

---

## 🟠 Level 3: 멱등성 & 트랜잭션
* 📄 [01_idempotent_producer_internals.py](./level-03-idempotent-transactions/01_idempotent_producer_internals.py)
* 📄 [02_transactional_produce_consume.py](./level-03-idempotent-transactions/02_transactional_produce_consume.py)
* 🚀 **실행 러너:** `python level-03-idempotent-transactions/03_transaction_runner.py`

---

## 🔴 Level 4: DLQ & 재시도 큐 패턴
* 📄 [01_dlq_poison_pill_handler.py](./level-04-dlq-poison-pill/01_dlq_poison_pill_handler.py)
* 📄 [02_retry_backoff_queue.py](./level-04-dlq-poison-pill/02_retry_backoff_queue.py)
* 📄 [03_python_kafka_master_runner.py](./level-04-dlq-poison-pill/03_python_kafka_master_runner.py)
* 🚀 **통합 실행:** `python level-04-dlq-poison-pill/03_python_kafka_master_runner.py`

---

## 🛠️ 실습 과제

1. **[Level 1 과제]** [01_fast_async_producer.py](./level-01-python-producer/01_fast_async_producer.py)에서 `batch.size`를 64KB(65536)로 늘리고 `linger.ms`를 50ms로 설정하여 대용량 처리 환경을 시뮬레이션하세요.
2. **[Level 2 과제]** [01_manual_commit_sync_async.py](./level-02-python-consumer/01_manual_commit_sync_async.py)에서 DB 저장이 실패했을 때 오프셋을 커밋하지 않고 재시도하도록 에러 블록을 보강하세요.
3. **[Level 3 과제]** [02_transactional_produce_consume.py](./level-03-idempotent-transactions/02_transactional_produce_consume.py)에서 `producer.abort_transaction()`이 호출되는 예외 시나리오를 추가하세요.
4. **[Level 4 과제]** [01_dlq_poison_pill_handler.py](./level-04-dlq-poison-pill/01_dlq_poison_pill_handler.py)를 실행하여 불량 메시지가 섞여도 컨슈머가 죽지 않고 정상 데이터만 마트에 적재되는지 검증하세요.

---

## 🎯 기술 면접 & 실무 Q&A

* **Q: Kafka 파이프라인에서 독약 메시지(Poison Pill)가 유입되었을 때 Dead Letter Queue (DLQ)가 필수적인 이유는?**
  * **A:** 컨슈머가 손상된 JSON이나 비즈니스 규칙을 위반한 메시지를 만났을 때, 예외 처리 없이 크래시가 나면 컨슈머가 재시작 후 **동일한 오프셋의 불량 메시지를 다시 읽고 또다시 크래시되는 '무한 재시작 루프(Crash Loop)'**에 빠져 전체 파이프라인이 멈추게 됩니다. DLQ 패턴을 적용하면 **파싱 불가능한 메시지만 별도의 DLQ 토픽으로 즉시 우회 적재하고 오프셋을 정상 커밋**하여, 정상적인 후속 메시지들의 실시간 처리를 1초의 중단 없이 유지할 수 있습니다.
