# Week 02 실습 과제 채점기 & 정답

[Week 02 README](../README.md)의 **🛠️ 실습 과제** 4개를 자동으로 채점합니다.
모든 명령은 `week-02-advanced-python/` 폴더에서 실행합니다. 표준 라이브러리만 사용합니다.

| 과제 | 수정할 레슨 파일 (기본 채점 대상) | 채점 명령 |
| --- | --- | --- |
| Exercise 1 - Payment Method Parser | `level-01-clean-code-typing/01_type_hints_dataclass.py` | `python3 exercises/check.py ex1` |
| Exercise 2 - Anomaly Filter Generator | `level-02-memory-streaming/01_generator_lazy_eval.py` | `python3 exercises/check.py ex2` |
| Exercise 3 - Non-Retryable Error Handling | `level-03-resilient-ingestion/02_exponential_backoff_retry.py` | `python3 exercises/check.py ex3` |
| Exercise 4 - Kafka Extractor Plugin | `level-04-oop-pipeline-architecture/03_plugin_pipeline_runner.py` | `python3 exercises/check.py ex4` |

- 레슨 파일 대신 복사본을 채점하려면 `--file 경로`를 붙입니다.
- 전체 채점: `python3 exercises/check.py --all`
- 정답과 해설: [`solutions/`](./solutions), [`solutions/ANSWERS.md`](./solutions/ANSWERS.md)

## 채점 기준 요약

- **ex1**: `payment_method: str` 필드가 있고, 미인식 값이나 누락 시 `'CARD'`, `to_dict()`에도 포함. 허용 목록 상수(이름에 `PAYMENT` 포함)를 두면 그 값이 보존되는지도 확인합니다.
- **ex2**: `filter_anomaly_amounts`가 **제너레이터 함수**이고 `amount > 50,000`만 제외하며, `main()` 파이프라인에 연결되어 처리 건수가 바뀌어야 합니다.
- **ex3**: 채점기는 `status_code` 속성과 `"HTTP 400 Bad Request"` 형태 메시지를 가진 예외를 던집니다. 4xx는 **1회 호출 후 즉시 raise**, 5xx·`TimeoutError`·`ConnectionResetError`는 재시도, `max_retries` 초과 시 마지막 예외를 raise 해야 합니다. 채점 중 `time.sleep`은 생략됩니다.
- **ex4**: `"kafka_stream"` 추출기가 레지스트리에 등록되고 `run_dynamic_pipeline("kafka_stream", "postgres_dw")`가 적재 단계까지 실행되어야 합니다.
