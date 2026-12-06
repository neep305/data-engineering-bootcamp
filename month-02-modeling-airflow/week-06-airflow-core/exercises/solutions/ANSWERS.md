# Week 06 실습 과제 해설

정답 파일은 레슨 파일 전체 복사본에 변경 사항을 더한 것입니다. `diff`로 비교해 보세요.

## Level 1 ([정답](./ex1_first_bash_python_dag.py))
`default_args`는 DAG 안의 모든 오퍼레이터 생성자에 기본 인자로 전달됩니다. 태스크마다 `retries=`를 반복해서 쓰지 않아도 되고, 특정 태스크만 다르게 하려면 그 오퍼레이터에 직접 지정해 덮어씁니다.

## Level 2 ([정답](./ex2_taskflow_validate_data.py))
- `transform_order_summary(validate_data(extract_order_data()))`처럼 함수 호출만 끼워 넣으면 XCom 전달과 의존성(`extract >> validate >> transform`)이 자동으로 바뀝니다.
- 검증 태스크가 입력과 같은 스키마(`{"orders": [...]}`)를 반환해야 하위 태스크 코드를 고치지 않아도 됩니다. 격리 건수는 별도 키로 함께 넘겨 모니터링에 활용합니다.
- 유효 레코드가 0건이면 `AirflowException`으로 실패시키는 정책도 흔히 씁니다(Week 08 Level 4 엔진 참고).

## Level 3 ([정답](./ex3_logical_date_hourly.py))
- `@hourly`이면 `data_interval_end - data_interval_start = 1시간(3600초)`이고, `@daily`는 24시간입니다.
- 예: logical_date가 `2026-08-30T13:00Z`인 DagRun은 `[13:00, 14:00)` 구간을 처리하고, **14:00이 지난 뒤** 실행됩니다. "실행 시각 = 구간 끝"이라는 점이 Airflow 스케줄링에서 가장 많이 헷갈리는 부분입니다.

## Level 4 ([정답](./ex4_sla_failure_callback.py))
- 실패 콜백이 호출되는 시점에는 태스크 인스턴스의 `end_date`/`duration`이 아직 기록되지 않았을 수 있어 `None`이 나오기 쉽습니다. `start_date`와 현재 시각의 차이로 직접 계산하면 항상 값을 채울 수 있습니다.
- 콜백이 페이로드를 `return`하도록 하면 단위 테스트(채점기)에서 출력 파싱 없이 검증할 수 있습니다.
