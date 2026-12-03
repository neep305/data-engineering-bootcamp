# 📂 Week 20: [Month 5 종합 미션] 실시간 스트리밍 파이프라인 구축 (Real-Time Streaming Pipeline)

> **💡 학습 가이드**  
> 5개월 차(Kafka KRaft 분산 클러스터, Python Producer/Consumer 멱등성, Spark Structured Streaming 윈도우/워터마크, Exactly-Once 싱크)에서 습득한 모든 기술을 결합하여, **서브세컨드(Sub-second) 초저지연 엔터프라이즈 실시간 스트리밍 파이프라인**을 완성합니다.  
> 본 가이드는 **실시간 이벤트 생성 & 프로듀서 헬스체크(Level 1)**부터 **Spark 실시간 이상 거래(Fraud) 필터 & 슬라이딩 윈도우(Level 2)**, **실시간 레이크하우스 싱크 & 지연시간 SLA 모니터링(Level 3)**, **Kafka KRaft + Spark E2E 프로젝트(Level 4)**까지 단계별로 체계화되어 있습니다.  
> **모든 레벨에는 실제 동작하는 독립 실행형 파이썬 스크립트 및 원클릭 검증 스크립트가 제공됩니다.**

---

## 🗺️ 학습 로드맵 & 실습 구성

```
[Level 1: 실시간 이벤트 생성 & 헬스체크 (Real-Time Generator)]
  ├─ 01_clickstream_event_generator.py  👉 실시간 클릭/결제 이벤트 스트림 시뮬레이터
  ├─ 02_producer_health_checker.py      👉 프로듀서 송신 상태 및 스키마 무결성 헬스체크
  └─ run.py                             👉 Level 1 통합 실행 러너

[Level 2: 실시간 이상 감지 & 슬라이딩 윈도우 (Fraud Detector)]
  ├─ 01_realtime_fraud_anomaly_stream.py 👉 음수 결제 및 고액 이상 거래 실시간 필터링
  ├─ 02_streaming_sliding_window.py     👉 1분 슬라이딩 윈도우 내 다중 결제(도용) 탐지
  └─ run.py                             👉 Level 2 통합 실행 러너

[Level 3: 레이크하우스 스트리밍 싱크 & SLA (Lakehouse Sink & SLA)]
  ├─ 01_lakehouse_streaming_sink.py     👉 파티셔닝 기반 실시간 레이크하우스 테이블 적재
  ├─ 02_latency_sla_monitor.py          👉 이벤트 발생 ➔ 싱크 도달 지연시간(Latency) 측정
  └─ run.py                             👉 Level 3 통합 실행 러너

[Level 4: Month 5 종합 실시간 스트리밍 프로젝트 (Production E2E)]
  ├─ scripts/streaming_pipeline_engine.py 👉 Micro-Batch + Fraud Filter + Lakehouse Sink 엔진
  ├─ docker-compose.yml                 👉 Kafka KRaft 클러스터 서비스 스택
  └─ run_e2e_streaming_mission.sh       👉 원클릭 종합 미션 자동화 검증 스크립트
```

---

## ⚙️ 환경 설정 (Setup) — 실행 전 필수

> **모든 레벨은 실제 Kafka 브로커 + 실제 Spark Structured Streaming 으로 동작합니다.** (더 이상 시뮬레이션이 아닙니다.)

### 1. Kafka 브로커 기동 (모든 레벨 공용)
Level 1~4 는 **`level-04-production-e2e/docker-compose.yml` 의 단일 KRaft 브로커(`localhost:9092`)를 공유**합니다. (레벨별로 9092 를 점유하는 별도 compose 를 만들지 마세요.)
```bash
cd level-04-production-e2e
docker compose up -d          # confluentinc/cp-kafka:7.5.0 (KRaft, 싱글 브로커)
# 브로커 도달 확인
python3 -c "from confluent_kafka.admin import AdminClient; print(AdminClient({'bootstrap.servers':'localhost:9092'}).list_topics(timeout=5).brokers)"
```

### 2. 파이썬 의존성 설치
```bash
pip install -r requirements.txt   # confluent-kafka==2.5.3, pyspark==3.5.1
```

### 3. Java 17 (Spark 필수) — Spark 스크립트 실행 전 반드시 설정
```bash
export JAVA_HOME=/path/to/java-17    # 예: /Users/<you>/Library/Java/.../jbr-17.0.7/Contents/Home
```

### 4. Spark-Kafka 커넥터
모든 Kafka 연동 SparkSession 은 아래 패키지를 자동 로드합니다 (최초 1회만 다운로드, 이후 `~/.ivy2` 캐시 사용).
```
--packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.1
# 코드에서는 .config("spark.jars.packages", "org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.1")
```

> 💡 **모든 스트리밍 잡은 `trigger(availableNow=True)` 로 유한(bounded)하게 동작**하여 시드된 이벤트를 모두 처리한 뒤 스스로 종료하고 결과를 `assert` 로 검증합니다. (무한 대기 없음)
> 💡 런타임 산출물(체크포인트/파케이/SQLite)은 모두 `/tmp` (`/tmp/w20_*`) 에 생성되어 저장소를 오염시키지 않습니다.
> 💡 **Level 4 원클릭 스크립트(`run_e2e_streaming_mission.sh`)는 이제 실제로 Kafka 브로커를 기동(`docker compose up -d`)하고 healthy 대기까지 수행**하므로, Level 4 만 실행할 경우 위 1번 단계를 건너뛰어도 됩니다.

---

## 🟢 Level 1: 실시간 이벤트 생성 & 헬스체크
* 📄 [01_clickstream_event_generator.py](./level-01-realtime-generator/01_clickstream_event_generator.py)
* 📄 [02_producer_health_checker.py](./level-01-realtime-generator/02_producer_health_checker.py)
* 🚀 **실행 러너:** `python level-01-realtime-generator/run.py`

---

## 🟡 Level 2: 실시간 이상 감지 & 슬라이딩 윈도우
* 📄 [01_realtime_fraud_anomaly_stream.py](./level-02-fraud-detector-stream/01_realtime_fraud_anomaly_stream.py)
* 📄 [02_streaming_sliding_window.py](./level-02-fraud-detector-stream/02_streaming_sliding_window.py)
* 🚀 **실행 러너:** `python level-02-fraud-detector-stream/run.py`

---

## 🟠 Level 3: 레이크하우스 스트리밍 싱크 & SLA
* 📄 [01_lakehouse_streaming_sink.py](./level-03-lakehouse-streaming-sink/01_lakehouse_streaming_sink.py)
* 📄 [02_latency_sla_monitor.py](./level-03-lakehouse-streaming-sink/02_latency_sla_monitor.py)
* 🚀 **실행 러너:** `python level-03-lakehouse-streaming-sink/run.py`

---

## 🔴 Level 4: Month 5 종합 실시간 스트리밍 프로젝트
* 📁 [level-04-production-e2e](./level-04-production-e2e)
* 🚀 **실행 스크립트:** `bash level-04-production-e2e/run_e2e_streaming_mission.sh`

---

## 🛠️ 실습 과제

1. **[Level 1 과제]** [01_clickstream_event_generator.py](./level-01-realtime-generator/01_clickstream_event_generator.py)에 IP 주소(`ip_address`)와 디바이스 타입(`device_type`) 메타데이터를 추가하세요.
2. **[Level 2 과제]** [01_realtime_fraud_anomaly_stream.py](./level-02-fraud-detector-stream/01_realtime_fraud_anomaly_stream.py)에 해외 IP(`country != 'KR'`)에서 발생한 결제를 별도 고위험 큐로 분류하는 룰을 추가하세요.
3. **[Level 3 과제]** [02_latency_sla_monitor.py](./level-03-lakehouse-streaming-sink/02_latency_sla_monitor.py)를 실행하여 평균 처리 지연시간(p95, p99 Latency) 집계 함수를 추가하세요.
4. **[Level 4 종합 미션]** [run_e2e_streaming_mission.sh](./level-04-production-e2e/run_e2e_streaming_mission.sh)를 실행하여 이상 거래가 성공적으로 필터링되고 레이크하우스에 안전하게 적재되는지 확인하세요.

---

## 🎯 기술 면접 & 실무 Q&A

* **Q: 실시간 스트리밍 아키텍처에서 Lambda 아키텍처와 Kappa 아키텍처의 차이 및 최근 트렌드는?**
  * **A:** **Lambda 아키텍처**는 배치 레이어(Hadoop/Spark)와 스피드 레이어(Kafka/Storm)를 별도로 운영하여 코드를 이중 작성하고 서빙 레이어에서 병합해야 하는 높은 복잡성을 가집니다. 반면 **Kappa 아키텍처**는 모든 데이터 처리를 **단일 스트리밍 파이프라인(Kafka + Flink/Spark Streaming)**으로 통합하고, 과거 데이터 재처리 역시 Kafka 로그 오프셋을 되돌려 스트리밍 엔진으로 일원화합니다. 최근에는 **Delta Lake / Apache Iceberg와 결합하여 실시간 스트림 적재와 대용량 배치 쿼리를 단일 레이크하우스 테이블에서 완벽히 지원하는 현대적 스트리밍 레이크하우스**가 업계 표준으로 자리잡았습니다.
