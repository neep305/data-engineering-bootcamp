# Week 02 실습 과제 해설

각 정답 파일은 레슨 파일 전체 복사본에 변경 사항을 더한 것입니다. `diff`로 원본과 비교해 보세요.
예: `diff level-02-memory-streaming/01_generator_lazy_eval.py exercises/solutions/ex2_generator_lazy_eval.py`

## Exercise 1 - Payment Method Parser ([정답](./ex1_type_hints_dataclass.py))
- dataclass는 기본값 없는 필드가 기본값 있는 필드보다 앞에 와야 하므로 `payment_method: str = "CARD"`를 `discount_code` 앞에 선언합니다.
- 파싱 로직(`from_raw_payload`)에서 공백 제거·대문자 정규화 후 화이트리스트에 없으면 `CARD`로 바꿉니다. 원천 데이터의 지저분한 값을 **경계에서 한 번** 정규화하는 것이 핵심입니다.

## Exercise 2 - Anomaly Filter Generator ([정답](./ex2_generator_lazy_eval.py))
- `for ... yield` 구조로 한 건씩 흘려보내므로 메모리는 여전히 O(1)입니다. 리스트 컴프리헨션(`[...]`)으로 만들면 지연 평가가 깨집니다.
- 체인 순서: `generate → filter_successful → filter_anomaly_amounts → apply_tax`. 필터를 계산 단계보다 앞에 두면 불필요한 연산을 줄일 수 있습니다.
- 결과: 유효 이벤트 90,000건 → 64,350건.

## Exercise 3 - Non-Retryable Error Handling ([정답](./ex3_exponential_backoff_retry.py))
- 상태 코드는 `status_code` 속성 → `response.status_code` → 메시지의 `HTTP NNN` 순서로 추출합니다.
- 4xx(429 제외)는 요청 자체가 잘못된 것이라 재시도해도 결과가 같고, 오히려 API 쿼터만 소모합니다. 429는 Rate Limit이므로 백오프 후 재시도 대상입니다.
- 상태 코드가 없는 `TimeoutError`/`ConnectionError`는 일시적 네트워크 장애로 보고 재시도합니다.

## Exercise 4 - Kafka Extractor Plugin ([정답](./ex4_plugin_pipeline_runner.py))
- 엔진(`run_dynamic_pipeline`)이나 레지스트리 코드는 한 줄도 바꾸지 않고 데코레이터 등록만으로 새 소스를 추가합니다(개방-폐쇄 원칙).
- 실제 Kafka 연동은 Month 5(Week 17~)에서 `confluent-kafka`로 다룹니다. 여기서는 토픽/파티션/오프셋 메타데이터를 가진 고정 메시지로 인터페이스만 맞춥니다.
