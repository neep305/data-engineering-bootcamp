# 📂 Week 19: Spark Structured Streaming 실시간 스트림 처리 (Structured Streaming)

> **💡 학습 가이드**  
> 실시간 빅데이터 스트리밍의 사실상 표준인 **Spark Structured Streaming**의 마이크로 배치 엔진, 3대 출력 모드, 이벤트 시간(Event-time) 기준 텀블링/슬라이딩 윈도우, **워터마크(Watermarking)**, RocksDB 상태 저장소 및 **Exactly-Once 멱등 싱크**를 마스터합니다.  
> 본 가이드는 **readStream & 출력 모드(Level 1)**부터 **텀블링 윈도우 & 워터마크(Level 2)**, **스트림-스트림 조인 & RocksDB(Level 3)**, **체크포인트 WAL & 멱등 foreachBatch(Level 4)**까지 단계별로 체계화되어 있습니다.  
> **모든 레벨은 실제 Kafka 브로커(localhost:9092)에서 데이터를 읽는 실제 PySpark Structured Streaming 스크립트로 동작하며, 통합 검증 러너가 제공됩니다.** (Mock 시뮬레이션 없음)

---

## ⚙️ 실습 환경 준비 (Setup)

본 주차 실습은 **실제 Kafka 브로커 + 실제 PySpark Structured Streaming**으로 동작합니다.

**1) Kafka 브로커 기동 (KRaft 단일 브로커)**
```bash
docker compose up -d          # confluentinc/cp-kafka:7.5.0, localhost:9092
# 브로커 확인
python3 -c "from confluent_kafka.admin import AdminClient; print(AdminClient({'bootstrap.servers':'localhost:9092'}).list_topics(timeout=5).brokers)"
```

**2) 파이썬 의존성 설치**
```bash
pip install -r requirements.txt   # pyspark==3.5.1, confluent-kafka==2.5.3
```

**3) Java 17 (JBR) 지정** — PySpark 3.5.x 는 Java 17 에서 구동합니다.
```bash
export JAVA_HOME=/Users/jason/Library/Java/JavaVirtualMachines/jbr-17.0.7/Contents/Home
```

**4) Spark-Kafka 커넥터** — 모든 스크립트는 SparkSession 에 커넥터 패키지를 자동 주입합니다.
```python
.config("spark.jars.packages", "org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.1")
```
> `spark-submit` 으로 실행할 경우: `--packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.1`

**설계 노트**
- 각 스크립트는 `confluent-kafka` 프로듀서로 토픽(`w19.*`)을 먼저 시딩한 뒤, `trigger(availableNow=True)` 로 **가용 데이터를 모두 처리하고 스스로 종료**하는 경계형(bounded) 스트리밍 쿼리를 실행합니다. → 무한 대기 없이 결정론적으로 검증 가능.
- 결과는 인메모리 싱크(`format("memory")`) 또는 `foreachBatch` 로 수집하여 실제 결과 행에 대해 `assert` 자기검증을 수행합니다.
- 체크포인트는 `/tmp/w19_chk_*` 아래에 생성되며 리런 시 자동 정리됩니다.

> **참고:** Level 3-01 조인 실습은 **실제 스트림-스트림(stream-stream) 조인**(양쪽 모두 `withWatermark` + 시간범위 제약)으로 구현·검증되었습니다.

---

## 🗺️ 학습 로드맵 & 실습 구성

```
[Level 1: 스트리밍 기초 & 출력 모드 (Streaming Basics)]
  ├─ 01_streaming_read_stream.py     👉 spark.readStream 및 마이크로 배치 흐름
  ├─ 02_output_modes_append_complete.py 👉 Append vs Complete vs Update 3대 출력 모드
  └─ 03_streaming_basics_runner.py   👉 Level 1 통합 실행 러너

[Level 2: 윈도우 집계 & 워터마크 (Window & Watermark)]
  ├─ 01_tumbling_window_event_time.py 👉 5분 고정 텀블링 윈도우 실시간 집계
  ├─ 02_watermark_late_data_drop.py  👉 withWatermark()를 통한 지연 데이터 폐기 & OOM 방지
  └─ 03_watermark_runner.py          👉 Level 2 통합 실행 러너

[Level 3: 스트림 조인 & 상태 저장소 (Stream Joins & State)]
  ├─ 01_stream_stream_join.py        👉 시간 범위 제약(Time Range) 기반 스트림-스트림 조인
  ├─ 02_state_store_rocksdb_tuning.py 👉 RocksDB State Store를 통한 무제한 상태 관리
  └─ 03_state_runner.py              👉 Level 3 통합 실행 러너

[Level 4: 장애 복구 & Exactly-Once 싱크 (Exactly-Once & Checkpoint)]
  ├─ 01_checkpoint_write_ahead_log.py 👉 WAL & Checkpoint 기반 무손실 장애 복구
  ├─ 02_idempotent_microbatch_sink.py 👉 writeStream.foreachBatch 멱등적 UPSERT 적재
  └─ 03_streaming_master_runner.py   👉 Week 19 전체 실습 마스터 검증 러너
```

---

## 🟢 Level 1: 스트리밍 기초 & 출력 모드
* 📄 [01_streaming_read_stream.py](./level-01-streaming-basics/01_streaming_read_stream.py)
* 📄 [02_output_modes_append_complete.py](./level-01-streaming-basics/02_output_modes_append_complete.py)
* 🚀 **실행 러너:** `python level-01-streaming-basics/03_streaming_basics_runner.py`

---

## 🟡 Level 2: 윈도우 집계 & 워터마크
* 📄 [01_tumbling_window_event_time.py](./level-02-window-watermark/01_tumbling_window_event_time.py)
* 📄 [02_watermark_late_data_drop.py](./level-02-window-watermark/02_watermark_late_data_drop.py)
* 🚀 **실행 러너:** `python level-02-window-watermark/03_watermark_runner.py`

---

## 🟠 Level 3: 스트림 조인 & 상태 저장소
* 📄 [01_stream_stream_join.py](./level-03-stream-joins-state/01_stream_stream_join.py)
* 📄 [02_state_store_rocksdb_tuning.py](./level-03-stream-joins-state/02_state_store_rocksdb_tuning.py)
* 🚀 **실행 러너:** `python level-03-stream-joins-state/03_state_runner.py`

---

## 🔴 Level 4: 장애 복구 & Exactly-Once 싱크
* 📄 [01_checkpoint_write_ahead_log.py](./level-04-exactly-once-sink/01_checkpoint_write_ahead_log.py)
* 📄 [02_idempotent_microbatch_sink.py](./level-04-exactly-once-sink/02_idempotent_microbatch_sink.py)
* 📄 [03_streaming_master_runner.py](./level-04-exactly-once-sink/03_streaming_master_runner.py)
* 🚀 **통합 실행:** `python level-04-exactly-once-sink/03_streaming_master_runner.py`

---

## 🛠️ 실습 과제

1. **[Level 1 과제]** [02_output_modes_append_complete.py](./level-01-streaming-basics/02_output_modes_append_complete.py)에서 단순 필터링(`SELECT * WHERE amount > 0`) 쿼리에서 사용할 수 있는 유일한 출력 모드가 왜 `Append`인지 서술하세요.
2. **[Level 2 과제]** [02_watermark_late_data_drop.py](./level-02-window-watermark/02_watermark_late_data_drop.py)에서 워터마크 지연 허용 시간을 30분으로 늘렸을 때 상태 메모리(State Store) 점유율 변화를 분석하세요.
3. **[Level 3 과제]** [02_state_store_rocksdb_tuning.py](./level-03-stream-joins-state/02_state_store_rocksdb_tuning.py)에서 기본 HDFS State Store가 수십만 유저의 윈도우 상태 관리 시 JVM GC 일시정지(Stop-the-world)를 유발하는 원인을 정리하세요.
4. **[Level 4 과제]** [02_idempotent_microbatch_sink.py](./level-04-exactly-once-sink/02_idempotent_microbatch_sink.py)를 실행하여 `foreachBatch` 재시도 시에도 데이터 중복이 발생하지 않는 멱등성을 확인하세요.

---

## 🎯 기술 면접 & 실무 Q&A

* **Q: Spark Structured Streaming에서 Watermarking(워터마킹)이 왜 필수적인가요?**
  * **A:** 실시간 스트리밍에서 상태 기반 집계(예: 1시간 윈도우별 유저 수 집계)를 수행할 때, 워터마크가 없다면 엔진은 '앞으로 1년 전의 지연 데이터가 도착할 수도 있다'고 가정하여 **과거 모든 시간대의 집계 상태를 메모리(State Store)에 영구히 유지**해야 하므로 필연적으로 **메모리 고갈(OOM)**이 발생합니다. `withWatermark('timestamp', '10 minutes')`를 설정하면 **'현재 최신 이벤트 시간 - 10분' 이전의 과거 윈도우 상태를 메모리에서 안전하게 정리(Purge)**하여 스트리밍 시스템이 무한히 안정적으로 구동될 수 있습니다.
