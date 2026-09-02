# 📂 Week 20: 실시간 파이프라인 & Month 5 종합 미션

---

## 1. 🎯 학습 목표
* 엔드투엔드 실시간 스트리밍 아키텍처(Kafka → Spark Streaming → Redis/NoSQL)를 완성합니다.
* 비정상 거래 탐지(Fraud Detection) 및 실시간 이상치 탐지 로직을 스트리밍 윈도우 연산으로 구현합니다.
* **[Month 5 미션]:** 가상 트래픽 생성기부터 실시간 집계 대시보드 저장소까지 완전한 실시간 파이프라인을 구축합니다.

---

## 2. 📖 핵심 아키텍처 다이어그램

```
[ Realtime Event Generator (Python) ]
                 │ (confluent-kafka Producer)
                 ▼
[ Apache Kafka Cluster (3 Partitions) ]
                 │ (Spark Structured Streaming)
                 ▼
[ PySpark Streaming Job (Watermark + 1-min Window) ]
                 │ (Alert Sink / ForeachBatch)
                 ▼
[ Redis / NoSQL (Real-time Metric Store) ]
                 │ (Web API / Dashboard)
                 ▼
[ Real-time Operations Dashboard ]
```

---

## 3. 🏆 Month 5 종합 미션 과제
* **시나리오:** 금융 이상 거래 탐지 시스템(FDS).
  1. 동일한 `card_number`로 1분 이내에 3회 이상 연속 결제가 발생하거나,
  2. 직전 거래와 다른 국가(Location)에서 5분 이내에 결제가 발생하는 경우,
  3. 실시간으로 위험 알림(Alert)을 감지하여 Redis Alert Set에 즉시 기록하는 스트리밍 파이프라인 구현.
* **필수 요구사항:**
  1. Docker Compose 기반 Kafka + Redis 환경 구성.
  2. 5분 Watermark 적용 및 Exactly-once 체크포인팅.
  3. 장애 시뮬레이션 후 스트림 복구 검증.

---

## 4. 🎯 기술 면접 & 실무 Q&A
* **Q: Lambda Architecture와 Kappa Architecture의 차이점 및 장단점은?**
  * **A:** **Lambda Architecture**는 실시간 속도를 위한 Speed Layer(Stream)와 데이터 정확성/재처리를 위한 Batch Layer를 둘 다 유지합니다. 두 레이어의 코드를 이중으로 관리해야 하는 복잡성이 단점입니다. **Kappa Architecture**는 배치 레이어를 없애고 오직 단일 스트리밍 파이프라인(Kafka + Flink/Spark)으로만 실시간 및 과거 재처리(Log Replay)를 모두 처리하여 아키텍처를 단순화합니다.
