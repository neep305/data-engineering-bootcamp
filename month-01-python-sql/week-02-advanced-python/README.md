# 📂 Week 02: 단계별로 정복하는 Data Engineering용 Python

> Advanced Python이 처음이라면 먼저 [Python Practice 선수 과정](./level-00-python-practice/README.md)을 완료하세요. 변수, 컬렉션, 함수, 예외 처리, 파일, 제너레이터, 클래스의 기초를 익힌 뒤 아래 Advanced Python 실습으로 넘어가면 됩니다.

> **💡 학습 가이드 / Course Overview**  
> 데이터 엔지니어링 실무에서 Python은 단순 스크립트 작성을 넘어 **대용량 파일 OOM 방지 스트리밍, 네트워크 일시 장애를 극복하는 API 수집기, Type-safe 데이터 검증, 객체지향(OOP) 파이프라인 프레임워크** 를 구축하는 핵심 프로그래밍 언어입니다.  
> 본 가이드는 **클린 코드 & 타입 안정성(Level 1)** 부터 **메모리 절약 제너레이터 & 청킹(Level 2)**, **탄력적 API 수집 & Rate Limiting(Level 3)**, **ABC & 컨텍스트 매니저 기반 OOP 아키텍처(Level 4)** 까지 난이도별 4단계로 구성되어 있습니다.  
> **모든 실습(Level 0 8개 + Level 1~4 12개, 총 20개)은 두 가지 형식으로 함께 제공됩니다.**
> - **`.py` (전체 코드 실행용):** 터미널에서 스크립트 전체를 한 번에 실행 (`python level-XX-.../NN_....py`)
> - **`.ipynb` (단계별 학습용 Jupyter Notebook):** 개념 설명, 셀 단위 실행, 중간 결과 검증, 연습 과제를 대화형으로 학습 (`pip install jupyterlab ipykernel` 후 `jupyter lab` 실행 또는 IDE Jupyter 확장으로 열기)

---

## 🗺️ 학습 로드맵 & 실습 스크립트 구성

```
[Level 0: Python Practice 선수 과정]
  ├─ 01_values_control_flow.py / .ipynb      👉 Values, Conditions, and Loops
  ├─ 02_functions_collections.py / .ipynb    👉 Functions and Collections
  ├─ 03_comprehensions_iterators.py / .ipynb 👉 Comprehensions and Iterator Basics
  ├─ 04_exceptions_files.py / .ipynb         👉 Exceptions and File I/O
  ├─ 05_modules_entrypoint.py / .ipynb       👉 Modules and Script Entry Points
  ├─ 06_classes_objects.py / .ipynb          👉 Classes, Instances, and Methods
  ├─ 07_sorting_slicing.py / .ipynb          👉 Sorting, Slicing, and List Processing
  └─ 08_grouping_aggregation.py / .ipynb     👉 Grouping and Aggregation

[Level 1: 클린 코드 & 타입 안정성 (Clean Code & Typing)]
  ├─ 01_type_hints_dataclass.py / .ipynb      👉 Type Hints & Dataclass Data Modeling and Serialization
  ├─ 02_pydantic_schema_validation.py / .ipynb 👉 Pydantic Schema Validation & Constraint Filtering
  └─ 03_structured_logging.py / .ipynb        👉 Structured JSON Logging & Error Traceback Formatting

[Level 2: OOM 방지 메모리 최적화 & 스트리밍 (Memory Streaming)]
  ├─ 01_generator_lazy_eval.py / .ipynb       👉 Generator (yield) Lazy Evaluation & Pipeline Chaining
  ├─ 02_chunked_file_processing.py / .ipynb   👉 Large File Streaming in 1,000-Row Chunks
  └─ 03_memory_profiler_benchmark.py / .ipynb 👉 tracemalloc Peak Memory Benchmark (List vs Generator)

[Level 3: 장애에 강한 API 수집 파이프라인 (Resilient Ingestion)]
  ├─ 01_http_session_connection_pool.py / .ipynb 👉 requests.Session TCP Connection Pool Performance Benchmark
  ├─ 02_exponential_backoff_retry.py / .ipynb    👉 Exponential Backoff with Full Jitter Resilience
  └─ 03_rate_limiter_throttling.py / .ipynb      👉 Token Bucket Rate Limiter for API Throttling Prevention

[Level 4: 확장 가능한 엔지니어링 설계 (OOP Pipeline Architecture)]
  ├─ 01_abc_pipeline_framework.py / .ipynb       👉 Abstract Base Class (ABC) ETL Contract & Dependency Injection
  ├─ 02_custom_context_manager.py / .ipynb       👉 Custom Context Manager for Atomic Transaction Rollback
  └─ 03_plugin_pipeline_runner.py / .ipynb       👉 Plugin Registry Pattern for Extensible Source/Sink Engines
```

---

## 🟢 Level 1: 클린 코드 & 타입 안정성 (Clean Code & Typing)

실무 데이터 파이프라인의 유지보수성과 신뢰성을 높이기 위한 구조화된 모델링과 표준 로깅을 익힙니다.

### 📚 핵심 개념
1. **Type Hints & Dataclass:** Use immutable dataclasses (`frozen=True`) with strict type annotations instead of primitive dicts to eliminate runtime typos and type errors.
2. **Pydantic Schema Validation:** Reject corrupt, negative, or malformed records at the pipeline boundary.
3. **Structured Logging:** Emit machine-readable JSON logs with contextual metadata for Datadog, CloudWatch, and ELK Stack indexing.

### 🛠️ 실습 파일 목록 & 영문 문제 지문 (Problem Statements)
* 📄 [01_type_hints_dataclass.py](./level-01-clean-code-typing/01_type_hints_dataclass.py) | 📓 [01_type_hints_dataclass.ipynb](./level-01-clean-code-typing/01_type_hints_dataclass.ipynb)
  * **Problem Statement:** Define an immutable `UserTransaction` data model with `@dataclass(frozen=True)` and type hints. Implement `from_raw_payload()` as a classmethod alternative constructor that converts raw dictionary values into the required Python types, applies defaults, and normalizes the currency code. Implement `to_dict()` to convert the dataclass to a dictionary and serialize `transacted_at` as an ISO 8601 string.
  * **핵심 개념:** `dataclass`는 데이터 보관용 클래스의 생성자와 출력 형식 등을 자동으로 만들어 줍니다. `frozen=True`는 생성된 거래의 필드가 실수로 변경되지 않도록 막습니다. `from_raw_payload()`는 반드시 `classmethod`여야 하는 것은 아니지만, 원시 데이터로 객체를 만드는 **대체 생성자**라는 의도를 `UserTransaction.from_raw_payload(...)` 형태로 표현합니다. `cls(...)`를 사용하면 호출한 클래스의 생성자를 실행하므로 상속에도 대응할 수 있습니다.

    ```python
    raw = {"amount": "1250.5", "currency": "krw"}

    # 원시 문자열을 모델이 요구하는 타입과 형식으로 변환하는 개념
    amount = float(raw["amount"])       # "1250.5" -> 1250.5
    currency = raw["currency"].upper()  # "krw" -> "KRW"
    ```

    `to_dict()`가 필요한 이유는 `datetime` 객체를 그대로 JSON으로 저장할 수 없기 때문입니다. 먼저 ISO 8601 문자열로 바꾸면 파일이나 API로 전달하기 쉬워집니다.
  * **Run:** `python level-01-clean-code-typing/01_type_hints_dataclass.py`
* 📄 [02_pydantic_schema_validation.py](./level-01-clean-code-typing/02_pydantic_schema_validation.py) | 📓 [02_pydantic_schema_validation.ipynb](./level-01-clean-code-typing/02_pydantic_schema_validation.ipynb)
  * **Problem Statement:** Define a Pydantic `UserRegistrationModel` that coerces integer-like age input, enforces `14 <= age <= 120` with `Field`, validates email structure and normalizes `signup_channel` with `field_validator`, defaults the channel to `WEB`, and generates `created_at` with `default_factory`. Construct the model directly from each raw payload and catch `ValidationError` so an invalid record does not stop the batch.
  * **핵심 개념:** 스키마 검증은 외부 데이터가 파이프라인 안으로 들어오는 경계에서 잘못된 레코드를 걸러내는 과정입니다. Pydantic 모델에 타입, 범위, 기본값, validator를 선언하면 `UserRegistrationModel(**payload)`를 호출할 때 변환과 검증이 한 번에 실행됩니다. 별도의 생성 메서드에서 같은 규칙을 다시 작성할 필요가 없습니다.

    ```python
    class UserRegistrationModel(BaseModel):
      age: int = Field(ge=14, le=120)

    user = UserRegistrationModel(age="28")
    print(user.age, type(user.age))  # 28 <class 'int'>

    UserRegistrationModel(age="10")
    # ValidationError: 14 이상이어야 함
    ```

    기본 모드에서는 `"28"`처럼 정수로 변환 가능한 문자열을 허용합니다. 문자열도 거부해야 한다면 `Field(strict=True, ge=14, le=120)` 또는 `StrictInt`를 사용합니다. 한 레코드의 `ValidationError`를 `try/except`로 처리하면 나머지 레코드는 계속 처리할 수 있습니다.
  * **Run:** `python level-01-clean-code-typing/02_pydantic_schema_validation.py`
* 📄 [03_structured_logging.py](./level-01-clean-code-typing/03_structured_logging.py) | 📓 [03_structured_logging.ipynb](./level-01-clean-code-typing/03_structured_logging.ipynb)
  * **Problem Statement:** Implement a custom `logging.Formatter` that writes timestamp, level, logger name, message, module, and line number as JSON, including a formatted traceback when exception information is present. Configure one human-readable `INFO` console handler and one `DEBUG` JSON Lines file handler, then verify both normal and exception logging.
  * **핵심 개념:** 일반 문자열 로그는 사람이 읽기 편하지만 프로그램이 필드별로 검색하기 어렵습니다. 구조화 로그는 한 줄을 하나의 JSON 객체로 기록하므로 로그 수집기가 `level`, `message`, `module` 등을 독립된 필드로 검색할 수 있습니다. 핸들러마다 레벨과 포맷을 다르게 설정하면 콘솔에는 중요한 로그만 간결하게 표시하고, 파일에는 디버깅 정보를 자세히 남길 수 있습니다.

    ```python
    # 일반 로그
    # ERROR 결제 변환 실패

    # 구조화 로그: level이나 tx_id로 검색 가능
    {"level": "ERROR", "message": "결제 변환 실패", "tx_id": "TX-01"}
    ```

    예외를 기록할 때 `logger.error(..., exc_info=True)`를 사용하면 오류 메시지뿐 아니라 발생 위치를 보여 주는 traceback도 함께 저장됩니다.
  * **Run:** `python level-01-clean-code-typing/03_structured_logging.py`

---

## 🟡 Level 2: OOM 방지 메모리 최적화 & 스트리밍 (Memory Streaming)

수십 GB 단위의 대용량 데이터를 처리할 때 메모리 고갈(Out-of-Memory)로 인한 프로세스 종료를 방지하는 스트리밍 기법을 학습합니다.

### 📚 핵심 개념
1. **Generator (`yield`) Lazy Evaluation:** Process arbitrarily large datasets with constant $O(1)$ memory consumption instead of loading all $O(N)$ elements into memory.
2. **Chunked Streaming:** Ingest large CSV or parquet files in batches (e.g., 1,000 records) to balance I/O throughput and heap footprint.
3. **Memory Profiling (`tracemalloc`):** Measure and prove peak memory usage differences between eager List loading and lazy Generator streaming.

### 🛠️ 실습 파일 목록 & 영문 문제 지문 (Problem Statements)
* 📄 [01_generator_lazy_eval.py](./level-02-memory-streaming/01_generator_lazy_eval.py) | 📓 [01_generator_lazy_eval.ipynb](./level-02-memory-streaming/01_generator_lazy_eval.ipynb)
  * **Problem Statement:** Lazily generate 100,000 synthetic transaction events, filter the stream to retain only events whose status is `SUCCESS`, and enrich each retained event with net amount and 10% VAT values. Chain the generator stages without materializing the full dataset, then consume the stream once to count processed events and aggregate gross revenue.
  * **핵심 개념:** 리스트는 모든 값을 먼저 메모리에 만들지만, 제너레이터는 소비자가 다음 값을 요청할 때 `yield` 지점까지 실행하여 한 건씩 전달합니다. 따라서 생성, 필터링, 세금 계산 단계를 연결해도 중간 결과 전체를 별도 리스트로 저장하지 않습니다.

    ```python
    def numbers():
        for number in range(1, 4):
            print("생성", number)
            yield number

    stream = numbers()  # 아직 "생성"이 출력되지 않음
    first = next(stream) # 이때 "생성 1"을 출력하고 1을 반환
    ```

    제너레이터 체인의 실제 흐름은 `이벤트 1건 생성 -> 상태 검사 -> 세금 계산 -> 집계`입니다. 한 건의 처리가 끝난 뒤 다음 이벤트로 이동하므로 입력 크기가 커져도 중간 데이터에 필요한 메모리는 크게 늘지 않습니다. 제너레이터는 한 번 소비하면 되돌릴 수 없다는 점에 주의합니다.
  * **Run:** `python level-02-memory-streaming/01_generator_lazy_eval.py`
* 📄 [02_chunked_file_processing.py](./level-02-memory-streaming/02_chunked_file_processing.py) | 📓 [02_chunked_file_processing.ipynb](./level-02-memory-streaming/02_chunked_file_processing.ipynb)
  * **Problem Statement:** Generate a 5,000-row sample transaction CSV and implement a generator that reads it into lists of at most 1,000 dictionaries at a time, including any final partial chunk. Process each chunk to count all rows and sum `price` only for `COMPLETED` transactions, report per-chunk and cumulative results, and remove the sample file after processing.
  * **핵심 개념:** 한 행씩 처리하면 메모리는 적게 들지만 I/O나 데이터베이스 작업을 효율적으로 묶기 어렵고, 파일 전체를 읽으면 메모리가 부족할 수 있습니다. 청킹은 데이터를 적당한 크기의 묶음으로 읽어 두 문제 사이의 균형을 잡습니다.

    ```python
    rows = [1, 2, 3, 4, 5]
    chunk_size = 2

    # 처리되는 묶음: [1, 2], [3, 4], [5]
    for start in range(0, len(rows), chunk_size):
        chunk = rows[start:start + chunk_size]
        print(chunk)
    ```

    실제 파일은 전체를 리스트로 만든 뒤 자르는 것이 아니라 읽는 즉시 현재 청크에 추가해야 합니다. 파일 끝에서 청크 크기보다 적게 남은 행도 `if chunk: yield chunk`로 반드시 반환해야 데이터가 누락되지 않습니다.
  * **Run:** `python level-02-memory-streaming/02_chunked_file_processing.py`
* 📄 [03_memory_profiler_benchmark.py](./level-02-memory-streaming/03_memory_profiler_benchmark.py) | 📓 [03_memory_profiler_benchmark.ipynb](./level-02-memory-streaming/03_memory_profiler_benchmark.ipynb)
  * **Problem Statement:** Process the same 500,000 synthetic records once with a fully materialized list and once with a generator, computing the same value sum in both cases. Use `tracemalloc` and `time.perf_counter()` to measure peak traced memory and elapsed time for each approach, then report the measured memory-saving ratio without assuming fixed memory values.
  * **핵심 개념:** 성능 최적화는 느낌이 아니라 같은 입력과 같은 결과를 기준으로 측정해야 합니다. `tracemalloc`은 Python이 할당한 메모리의 현재값과 최고값을 추적하고, `time.perf_counter()`는 짧은 실행 시간을 정밀하게 측정합니다.

    ```python
    # 전체 값이 즉시 메모리에 존재
    eager = [number * 2 for number in range(1_000_000)]

    # 계산 규칙만 보관하고 값을 요청할 때 생성
    lazy = (number * 2 for number in range(1_000_000))
    ```

    제너레이터가 보통 메모리를 크게 절약하더라도 실행 시간이 항상 더 빠른 것은 아닙니다. 또한 측정값은 Python 버전과 실행 환경에 따라 달라지므로 고정된 MB 수치보다 동일 환경에서 측정한 피크 메모리 비율을 비교합니다.
  * **Run:** `python level-02-memory-streaming/03_memory_profiler_benchmark.py`

---

## 🟠 Level 3: 장애에 강한 API 수집 파이프라인 (Resilient Ingestion)

네트워크 단절, 5xx 서버 에러, 429 Too Many Requests 등 외부 환경의 불안정성을 극복하는 수집기를 구축합니다.

### 📚 핵심 개념
1. **HTTP Session & Connection Pooling:** Reuse TCP 3-way handshakes and TLS sessions with `requests.Session` for 3~5x faster API ingestion.
2. **Exponential Backoff & Full Jitter:** Multiply retry backoff intervals ($2^n$) with randomized jitter to prevent the "Thundering Herd" stampede on recovering servers.
3. **Token Bucket Rate Limiting:** Enforce upstream rate limits (e.g., 4 requests/sec) to avoid HTTP 429 throttling and IP bans.

### 🛠️ 실습 파일 목록 & 영문 문제 지문 (Problem Statements)
* 📄 [01_http_session_connection_pool.py](./level-03-resilient-ingestion/01_http_session_connection_pool.py) | 📓 [01_http_session_connection_pool.ipynb](./level-03-resilient-ingestion/01_http_session_connection_pool.ipynb)
  * **Problem Statement:** Send five sequential requests to `https://httpbin.org/get` first with individual `requests.get()` calls and then through one reusable `requests.Session`. Measure the elapsed time of each approach to observe HTTP connection pooling and keep-alive behavior, close the session afterward, and provide an explanatory fallback when `requests` is unavailable.
  * **핵심 개념:** 같은 서버에 요청할 때마다 새 연결을 만들면 TCP 연결과 HTTPS 보안 협상을 반복해야 합니다. `requests.Session`은 연결 풀을 유지하여 재사용 가능한 연결이 있으면 다음 요청에 활용합니다. 전화할 때마다 본인 확인을 처음부터 하는 방식과 한 번 연결된 통화를 유지하는 방식의 차이로 생각할 수 있습니다.

    ```python
    import requests

    with requests.Session() as session:
        session.get("https://example.com/users")
        session.get("https://example.com/orders")
        # 같은 호스트의 연결을 재사용할 가능성이 있음
    ```

    네트워크 상태와 서버 정책에 따라 측정 결과는 달라질 수 있으므로, 짧은 단일 실행만으로 일정한 성능 향상 배수를 보장할 수는 없습니다. 핵심은 반복 요청에서 연결 설정 비용을 줄일 수 있다는 점입니다.
  * **Run:** `python level-03-resilient-ingestion/01_http_session_connection_pool.py`
* 📄 [02_exponential_backoff_retry.py](./level-03-resilient-ingestion/02_exponential_backoff_retry.py) | 📓 [02_exponential_backoff_retry.ipynb](./level-03-resilient-ingestion/02_exponential_backoff_retry.ipynb)
  * **Problem Statement:** Implement a retry function that calls an operation with its current attempt number, retries caught exceptions up to a configurable maximum, and waits between attempts using capped exponential backoff with Full Jitter. Simulate an API operation that raises `ConnectionResetError` for HTTP 503 failures on its first two attempts and succeeds on the third, while re-raising the final exception if all attempts fail.
  * **핵심 개념:** 일시 장애가 발생하자마자 계속 재요청하면 복구 중인 서버에 더 큰 부하를 줍니다. 지수 백오프는 재시도 간격의 상한을 `base_delay * 2^(attempt - 1)`처럼 늘립니다. Full Jitter는 `0`부터 그 상한 사이의 임의 시간을 선택하여 여러 클라이언트가 동시에 다시 몰리는 현상을 줄입니다.

    ```python
    # base_delay가 0.5초일 때 각 시도의 대기 상한
    # 1차 실패: 0.5초, 2차 실패: 1.0초, 3차 실패: 2.0초
    upper_bound = 0.5 * (2 ** (attempt - 1))
    sleep_time = random.uniform(0, upper_bound)
    ```

    모든 오류를 재시도해서는 안 됩니다. 연결 끊김이나 HTTP 503처럼 일시적인 오류는 재시도할 수 있지만, 잘못된 요청을 뜻하는 HTTP 400 등은 기다려도 해결되지 않으므로 즉시 실패시키는 것이 일반적입니다.
  * **Run:** `python level-03-resilient-ingestion/02_exponential_backoff_retry.py`
* 📄 [03_rate_limiter_throttling.py](./level-03-resilient-ingestion/03_rate_limiter_throttling.py) | 📓 [03_rate_limiter_throttling.ipynb](./level-03-resilient-ingestion/03_rate_limiter_throttling.ipynb)
  * **Problem Statement:** Implement a token-bucket rate limiter with configurable refill rate and burst capacity. Refill tokens according to elapsed time, consume one token per request, and sleep only long enough to obtain a missing token. Demonstrate the limiter by issuing 10 simulated requests with a refill rate and capacity of four tokens, recording each request's elapsed time and the overall average throughput.
  * **핵심 개념:** 토큰 버킷은 요청을 보내려면 토큰을 하나 지불하게 하는 방식입니다. 토큰은 일정 속도로 다시 채워지고 버킷의 최대 용량을 넘을 수 없습니다. `rate=4`, `capacity=4`이면 처음 저장된 토큰으로 최대 4개 요청을 즉시 보낼 수 있고, 이후에는 초당 4개 속도로 토큰이 보충됩니다.

    ```text
    시작:  [● ● ● ●]  -> 4개 요청을 즉시 허용
    소진:  [       ]
    0.25초 후: [●]     -> 다음 요청 1개 허용
    ```

    따라서 “초당 4개”는 모든 1초 구간에서 요청이 정확히 4개라는 뜻이 아닙니다. 토큰 버킷은 장기 평균 속도를 제한하면서도 `capacity` 범위의 짧은 버스트를 허용합니다.
  * **Run:** `python level-03-resilient-ingestion/03_rate_limiter_throttling.py`

---

## 🔴 Level 4: 확장 가능한 엔지니어링 설계 (OOP Pipeline Architecture)

객체지향 설계(OOP) 원칙과 디자인 패턴을 적용하여 새로운 소스/타겟이 추가되어도 기존 코드를 수정하지 않는 확장 가능한 파이프라인 프레임워크를 만듭니다.

### 📚 핵심 개념
1. **Abstract Base Classes (`ABC`):** Enforce consistent interfaces for `BaseExtractor`, `BaseTransformer`, and `BaseLoader`.
2. **Context Managers (`__enter__`, `__exit__`):** Guarantee automated transaction commits, exception rollbacks, and resource cleanups.
3. **Plugin Registry & Factory Pattern:** Dynamically assemble multi-source and multi-sink ETL pipelines using decorators without hardcoded conditionals.

### 🛠️ 실습 파일 목록 & 영문 문제 지문 (Problem Statements)
* 📄 [01_abc_pipeline_framework.py](./level-04-oop-pipeline-architecture/01_abc_pipeline_framework.py) | 📓 [01_abc_pipeline_framework.ipynb](./level-04-oop-pipeline-architecture/01_abc_pipeline_framework.ipynb)
  * **Problem Statement:** Define `BaseExtractor`, `BaseTransformer`, and `BaseLoader` contracts with `ABC` and `@abstractmethod`. Build an `EtlPipeline` that receives concrete implementations through constructor dependency injection and runs extract, transform, and load in order. Demonstrate the pipeline with a mock extractor, a transformer that keeps active users and normalizes their names, and a console loader that returns the loaded record count.
  * **핵심 개념:** 추상 기본 클래스는 구현 클래스가 반드시 제공해야 하는 메서드의 계약을 정의합니다. 예를 들어 모든 추출기가 `extract()`를 구현한다는 계약이 있으면 파이프라인은 데이터가 API에서 오는지 CSV에서 오는지 알 필요 없이 같은 방식으로 호출할 수 있습니다.

    ```python
    class CsvExtractor(BaseExtractor):
        def extract(self):
            return [{"source": "csv"}]

    class ApiExtractor(BaseExtractor):
        def extract(self):
            return [{"source": "api"}]
    ```

    의존성 주입은 `EtlPipeline` 내부에서 `CsvExtractor()`를 직접 만들지 않고 외부에서 필요한 객체를 전달하는 방식입니다. `EtlPipeline(ApiExtractor(), transformer, loader)`처럼 조립만 바꾸어 구현을 교체할 수 있고, 테스트에서는 가짜 구현을 넣기 쉽습니다.
  * **Run:** `python level-04-oop-pipeline-architecture/01_abc_pipeline_framework.py`
* 📄 [02_custom_context_manager.py](./level-04-oop-pipeline-architecture/02_custom_context_manager.py) | 📓 [02_custom_context_manager.ipynb](./level-04-oop-pipeline-architecture/02_custom_context_manager.ipynb)
  * **Problem Statement:** Implement a SQLite transaction context manager whose `__enter__()` method opens a connection and returns a cursor. In `__exit__()`, commit when the `with` block succeeds, roll back when it raises, always close the connection, and return `False` so exceptions propagate. Demonstrate both a successful transaction and a forced-error rollback handled by the caller.
  * **핵심 개념:** 컨텍스트 매니저는 자원을 얻는 과정과 반드시 수행해야 하는 정리 과정을 `with` 문으로 묶습니다. `__enter__()`는 블록 시작 시 실행되고, `__exit__()`는 정상 종료와 예외 발생 여부에 관계없이 블록을 나갈 때 실행됩니다.

    ```python
    with DatabaseTransactionManager() as cursor:
        cursor.execute("INSERT INTO payments VALUES (?, ?)", ("P1", 1000))
        # 정상 종료 -> commit 후 연결 종료
        # 예외 발생 -> rollback 후 연결 종료
    ```

    `__exit__()`이 `False`를 반환하면 rollback을 수행한 뒤에도 원래 예외가 호출자에게 전달됩니다. rollback은 데이터베이스 상태를 복구하는 일이고, 예외 전파는 실패 사실을 상위 코드에 알리는 일이므로 두 동작은 서로 대체하지 않습니다.
  * **Run:** `python level-04-oop-pipeline-architecture/02_custom_context_manager.py`
* 📄 [03_plugin_pipeline_runner.py](./level-04-oop-pipeline-architecture/03_plugin_pipeline_runner.py) | 📓 [03_plugin_pipeline_runner.ipynb](./level-04-oop-pipeline-architecture/03_plugin_pipeline_runner.ipynb)
  * **Problem Statement:** Build a `PluginRegistry` with class-level extractor and loader dictionaries, registration decorators, and factory methods that instantiate plugins by name or reject unknown names. Register CSV and REST API extractors plus PostgreSQL and S3 Parquet loaders. Implement a runner that selects source and target plugins from string configuration, marks extracted records as processed, and executes two source-to-target combinations.
  * **핵심 개념:** 레지스트리는 문자열 이름과 구현 클래스를 딕셔너리에 연결합니다. 팩토리 메서드는 이름으로 클래스를 찾아 객체를 생성합니다. 실행 코드에 긴 `if/elif` 분기를 두지 않아도 새 플러그인이 자신을 등록할 수 있다는 것이 장점입니다.

    ```python
    registry = {}

    def register(name):
        def decorator(plugin_class):
            registry[name] = plugin_class
            return plugin_class
        return decorator

    @register("csv")
    class CsvExtractor:
        pass

    extractor = registry["csv"]()  # 등록된 클래스로 객체 생성
    ```

    `PluginRegistry`의 클래스 딕셔너리는 모든 호출이 같은 등록 정보를 공유하게 합니다. 새 Kafka 추출기를 추가할 때 실행 엔진을 수정하는 대신 `@PluginRegistry.register_extractor("kafka_stream")`로 등록하면 기존 팩토리 경로에서 선택할 수 있습니다.
  * **Run:** `python level-04-oop-pipeline-architecture/03_plugin_pipeline_runner.py`

---

## 🛠️ 실습 과제 (Hands-On Exercises)

> ✅ **자동 채점 & 정답:** 과제를 풀고 [`exercises/check.py`](./exercises/README.md)로 채점하세요. 정답과 해설은 [`exercises/solutions/`](./exercises/solutions/ANSWERS.md)에 있습니다.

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
