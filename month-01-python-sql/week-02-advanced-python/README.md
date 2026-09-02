# 📂 Week 02: 단계별로 정복하는 Data Engineering용 Python (Advanced Python)

> **💡 학습 가이드 / Course Overview**  
> 데이터 엔지니어링 실무에서 Python은 단순 스크립트 작성을 넘어 **대용량 파일 OOM 방지 스트리밍, 네트워크 일시 장애를 극복하는 API 수집기, Type-safe 데이터 검증, 객체지향(OOP) 파이프라인 프레임워크** 를 구축하는 핵심 프로그래밍 언어입니다.  
> 본 가이드는 **클린 코드 & 타입 안정성(Level 1)** 부터 **메모리 절약 제너레이터 & 청킹(Level 2)**, **탄력적 API 수집 & Rate Limiting(Level 3)**, **ABC & 컨텍스트 매니저 기반 OOP 아키텍처(Level 4)** 까지 난이도별 4단계로 구성되어 있습니다.  
> **모든 레벨에는 각각 3개씩, 총 12개의 실제 독립 실행 가능한 Python 스크립트가 제공됩니다.**

---

## 🗺️ 학습 로드맵 & 실습 스크립트 구성

```
[Level 1: 클린 코드 & 타입 안정성 (Clean Code & Typing)]
  ├─ 01_type_hints_dataclass.py      👉 Type Hints & Dataclass Data Modeling and Serialization
  ├─ 02_pydantic_schema_validation.py 👉 Pydantic Schema Validation & Constraint Filtering
  └─ 03_structured_logging.py        👉 Structured JSON Logging & Error Traceback Formatting

[Level 2: OOM 방지 메모리 최적화 & 스트리밍 (Memory Streaming)]
  ├─ 01_generator_lazy_eval.py       👉 Generator (yield) Lazy Evaluation & Pipeline Chaining
  ├─ 02_chunked_file_processing.py   👉 Large File Streaming in 1,000-Row Chunks
  └─ 03_memory_profiler_benchmark.py 👉 tracemalloc Peak Memory Benchmark (List vs Generator)

[Level 3: 장애에 강한 API 수집 파이프라인 (Resilient Ingestion)]
  ├─ 01_http_session_connection_pool.py 👉 requests.Session TCP Connection Pool Performance Benchmark
  ├─ 02_exponential_backoff_retry.py    👉 Exponential Backoff with Full Jitter Resilience
  └─ 03_rate_limiter_throttling.py      👉 Token Bucket Rate Limiter for API Throttling Prevention

[Level 4: 확장 가능한 엔지니어링 설계 (OOP Pipeline Architecture)]
  ├─ 01_abc_pipeline_framework.py       👉 Abstract Base Class (ABC) ETL Contract & Dependency Injection
  ├─ 02_custom_context_manager.py       👉 Custom Context Manager for Atomic Transaction Rollback
  └─ 03_plugin_pipeline_runner.py       👉 Plugin Registry Pattern for Extensible Source/Sink Engines
```

---

## 🟢 Level 1: 클린 코드 & 타입 안정성 (Clean Code & Typing)

실무 데이터 파이프라인의 유지보수성과 신뢰성을 높이기 위한 구조화된 모델링과 표준 로깅을 익힙니다.

### 📚 핵심 개념
1. **Type Hints & Dataclass:** Use immutable dataclasses (`frozen=True`) with strict type annotations instead of primitive dicts to eliminate runtime typos and type errors.
2. **Pydantic Schema Validation:** Reject corrupt, negative, or malformed records at the pipeline boundary.
3. **Structured Logging:** Emit machine-readable JSON logs with contextual metadata for Datadog, CloudWatch, and ELK Stack indexing.

### 🛠️ 실습 파일 목록 & 영문 문제 지문 (Problem Statements)
* 📄 [01_type_hints_dataclass.py](./level-01-clean-code-typing/01_type_hints_dataclass.py)
  * **Problem Statement:** Define an immutable `UserTransaction` data model with `@dataclass(frozen=True)` and type hints. Implement `from_raw_payload()` as a classmethod alternative constructor that converts raw dictionary values into the required Python types, applies defaults, and normalizes the currency code. Implement `to_dict()` to convert the dataclass to a dictionary and serialize `transacted_at` as an ISO 8601 string.
  * **Run:** `python level-01-clean-code-typing/01_type_hints_dataclass.py`
* 📄 [02_pydantic_schema_validation.py](./level-01-clean-code-typing/02_pydantic_schema_validation.py)
  * **Problem Statement:** Define a `UserRegistrationModel` based on Pydantic's `BaseModel`. Implement `validate_and_create()` to reject email addresses that do not contain both `@` and `.`, convert `age` to an integer and enforce the range `14 <= age <= 120`, normalize `signup_channel` to uppercase with `WEB` as its default, and supply the current ISO timestamp when `created_at` is missing. Process valid and invalid sample payloads without stopping the batch.
  * **Run:** `python level-01-clean-code-typing/02_pydantic_schema_validation.py`
* 📄 [03_structured_logging.py](./level-01-clean-code-typing/03_structured_logging.py)
  * **Problem Statement:** Implement a custom `logging.Formatter` that writes timestamp, level, logger name, message, module, and line number as JSON, including a formatted traceback when exception information is present. Configure one human-readable `INFO` console handler and one `DEBUG` JSON Lines file handler, then verify both normal and exception logging.
  * **Run:** `python level-01-clean-code-typing/03_structured_logging.py`

---

## 🟡 Level 2: OOM 방지 메모리 최적화 & 스트리밍 (Memory Streaming)

수십 GB 단위의 대용량 데이터를 처리할 때 메모리 고갈(Out-of-Memory)로 인한 프로세스 종료를 방지하는 스트리밍 기법을 학습합니다.

### 📚 핵심 개념
1. **Generator (`yield`) Lazy Evaluation:** Process arbitrarily large datasets with constant $O(1)$ memory consumption instead of loading all $O(N)$ elements into memory.
2. **Chunked Streaming:** Ingest large CSV or parquet files in batches (e.g., 1,000 records) to balance I/O throughput and heap footprint.
3. **Memory Profiling (`tracemalloc`):** Measure and prove peak memory usage differences between eager List loading and lazy Generator streaming.

### 🛠️ 실습 파일 목록 & 영문 문제 지문 (Problem Statements)
* 📄 [01_generator_lazy_eval.py](./level-02-memory-streaming/01_generator_lazy_eval.py)
  * **Problem Statement:** Lazily generate 100,000 synthetic transaction events, filter the stream to retain only events whose status is `SUCCESS`, and enrich each retained event with net amount and 10% VAT values. Chain the generator stages without materializing the full dataset, then consume the stream once to count processed events and aggregate gross revenue.
  * **Run:** `python level-02-memory-streaming/01_generator_lazy_eval.py`
* 📄 [02_chunked_file_processing.py](./level-02-memory-streaming/02_chunked_file_processing.py)
  * **Problem Statement:** Generate a 5,000-row sample transaction CSV and implement a generator that reads it into lists of at most 1,000 dictionaries at a time, including any final partial chunk. Process each chunk to count all rows and sum `price` only for `COMPLETED` transactions, report per-chunk and cumulative results, and remove the sample file after processing.
  * **Run:** `python level-02-memory-streaming/02_chunked_file_processing.py`
* 📄 [03_memory_profiler_benchmark.py](./level-02-memory-streaming/03_memory_profiler_benchmark.py)
  * **Problem Statement:** Process the same 500,000 synthetic records once with a fully materialized list and once with a generator, computing the same value sum in both cases. Use `tracemalloc` and `time.perf_counter()` to measure peak traced memory and elapsed time for each approach, then report the measured memory-saving ratio without assuming fixed memory values.
  * **Run:** `python level-02-memory-streaming/03_memory_profiler_benchmark.py`

---

## 🟠 Level 3: 장애에 강한 API 수집 파이프라인 (Resilient Ingestion)

네트워크 단절, 5xx 서버 에러, 429 Too Many Requests 등 외부 환경의 불안정성을 극복하는 수집기를 구축합니다.

### 📚 핵심 개념
1. **HTTP Session & Connection Pooling:** Reuse TCP 3-way handshakes and TLS sessions with `requests.Session` for 3~5x faster API ingestion.
2. **Exponential Backoff & Full Jitter:** Multiply retry backoff intervals ($2^n$) with randomized jitter to prevent the "Thundering Herd" stampede on recovering servers.
3. **Token Bucket Rate Limiting:** Enforce upstream rate limits (e.g., 4 requests/sec) to avoid HTTP 429 throttling and IP bans.

### 🛠️ 실습 파일 목록 & 영문 문제 지문 (Problem Statements)
* 📄 [01_http_session_connection_pool.py](./level-03-resilient-ingestion/01_http_session_connection_pool.py)
  * **Problem Statement:** Send five sequential requests to `https://httpbin.org/get` first with individual `requests.get()` calls and then through one reusable `requests.Session`. Measure the elapsed time of each approach to observe HTTP connection pooling and keep-alive behavior, close the session afterward, and provide an explanatory fallback when `requests` is unavailable.
  * **Run:** `python level-03-resilient-ingestion/01_http_session_connection_pool.py`
* 📄 [02_exponential_backoff_retry.py](./level-03-resilient-ingestion/02_exponential_backoff_retry.py)
  * **Problem Statement:** Implement a retry function that calls an operation with its current attempt number, retries caught exceptions up to a configurable maximum, and waits between attempts using capped exponential backoff with Full Jitter. Simulate an API operation that raises `ConnectionResetError` for HTTP 503 failures on its first two attempts and succeeds on the third, while re-raising the final exception if all attempts fail.
  * **Run:** `python level-03-resilient-ingestion/02_exponential_backoff_retry.py`
* 📄 [03_rate_limiter_throttling.py](./level-03-resilient-ingestion/03_rate_limiter_throttling.py)
  * **Problem Statement:** Implement a token-bucket rate limiter with configurable refill rate and burst capacity. Refill tokens according to elapsed time, consume one token per request, and sleep only long enough to obtain a missing token. Demonstrate the limiter by issuing 10 simulated requests with a refill rate and capacity of four tokens, recording each request's elapsed time and the overall average throughput.
  * **Run:** `python level-03-resilient-ingestion/03_rate_limiter_throttling.py`

---

## 🔴 Level 4: 확장 가능한 엔지니어링 설계 (OOP Pipeline Architecture)

객체지향 설계(OOP) 원칙과 디자인 패턴을 적용하여 새로운 소스/타겟이 추가되어도 기존 코드를 수정하지 않는 확장 가능한 파이프라인 프레임워크를 만듭니다.

### 📚 핵심 개념
1. **Abstract Base Classes (`ABC`):** Enforce consistent interfaces for `BaseExtractor`, `BaseTransformer`, and `BaseLoader`.
2. **Context Managers (`__enter__`, `__exit__`):** Guarantee automated transaction commits, exception rollbacks, and resource cleanups.
3. **Plugin Registry & Factory Pattern:** Dynamically assemble multi-source and multi-sink ETL pipelines using decorators without hardcoded conditionals.

### 🛠️ 실습 파일 목록 & 영문 문제 지문 (Problem Statements)
* 📄 [01_abc_pipeline_framework.py](./level-04-oop-pipeline-architecture/01_abc_pipeline_framework.py)
  * **Problem Statement:** Define `BaseExtractor`, `BaseTransformer`, and `BaseLoader` contracts with `ABC` and `@abstractmethod`. Build an `EtlPipeline` that receives concrete implementations through constructor dependency injection and runs extract, transform, and load in order. Demonstrate the pipeline with a mock extractor, a transformer that keeps active users and normalizes their names, and a console loader that returns the loaded record count.
  * **Run:** `python level-04-oop-pipeline-architecture/01_abc_pipeline_framework.py`
* 📄 [02_custom_context_manager.py](./level-04-oop-pipeline-architecture/02_custom_context_manager.py)
  * **Problem Statement:** Implement a SQLite transaction context manager whose `__enter__()` method opens a connection and returns a cursor. In `__exit__()`, commit when the `with` block succeeds, roll back when it raises, always close the connection, and return `False` so exceptions propagate. Demonstrate both a successful transaction and a forced-error rollback handled by the caller.
  * **Run:** `python level-04-oop-pipeline-architecture/02_custom_context_manager.py`
* 📄 [03_plugin_pipeline_runner.py](./level-04-oop-pipeline-architecture/03_plugin_pipeline_runner.py)
  * **Problem Statement:** Build a `PluginRegistry` with class-level extractor and loader dictionaries, registration decorators, and factory methods that instantiate plugins by name or reject unknown names. Register CSV and REST API extractors plus PostgreSQL and S3 Parquet loaders. Implement a runner that selects source and target plugins from string configuration, marks extracted records as processed, and executes two source-to-target combinations.
  * **Run:** `python level-04-oop-pipeline-architecture/03_plugin_pipeline_runner.py`

---

## 🛠️ 실습 과제 (Hands-On Exercises)

1. **[Exercise 1 - Level 1: Payment Method Parser]**  
   * **Task:** In [01_type_hints_dataclass.py](./level-01-clean-code-typing/01_type_hints_dataclass.py), add a `payment_method: str` field to the dataclass. If an unrecognized payment method is supplied, default it to `'CARD'` inside the classmethod parser.
2. **[Exercise 2 - Level 2: Anomaly Filter Generator]**  
   * **Task:** In [01_generator_lazy_eval.py](./level-02-memory-streaming/01_generator_lazy_eval.py), implement an additional generator stage (`filter_anomaly_amounts`: exclude transactions > 50,000 KRW) and chain it into the streaming pipeline.
3. **[Exercise 3 - Level 3: Non-Retryable Error Handling]**  
   * **Task:** Modify [02_exponential_backoff_retry.py](./level-03-resilient-ingestion/02_exponential_backoff_retry.py) to immediately abort and raise on non-retryable 4xx client errors (e.g., 400 Bad Request, 401 Unauthorized), while retrying on 5xx server errors and network timeouts.
4. **[Exercise 4 - Level 4: Registering a Kafka Extractor Plugin]**  
   * **Task:** In [03_plugin_pipeline_runner.py](./level-04-oop-pipeline-architecture/03_plugin_pipeline_runner.py), implement and register a new `@register_extractor("kafka_stream")` plugin class, and verify that `run_dynamic_pipeline("kafka_stream", "postgres_dw")` succeeds.

---

## 🎯 기술 면접 & 실무 Q&A (Technical Interview Q&A)

* **Q: Why are Python Generators (`yield`) indispensable when processing big data files in ETL pipelines?**
  * **A:** Standard Python lists allocate all elements in heap memory immediately upon creation ($O(N)$ space complexity). Attempting to load a multi-gigabyte file into a list will exceed system memory and trigger an OS Out-Of-Memory (OOM) kill. Generators evaluate lazily, yielding exactly one record at a time. This guarantees a constant $O(1)$ memory footprint (<1MB) regardless of whether the pipeline processes 10,000 or 100,000,000 records.

* **Q: What is the purpose of adding "Full Jitter" to Exponential Backoff in distributed systems?**
  * **A:** When an upstream server experiences a temporary outage, multiple client workers fail simultaneously and wait using identical deterministic backoff intervals ($2^1, 2^2, 2^3...$). When the backoff timer expires, all workers retry at the exact same millisecond, creating a "Thundering Herd" stampede that crashes the recovering server again. Adding Full Jitter ($t = \text{random}(0, 2^n)$) spreads retry requests evenly across time, smoothing the load on the upstream service.
