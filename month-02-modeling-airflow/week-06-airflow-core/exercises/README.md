# Week 06 실습 과제 채점기 & 정답

[Week 06 README](../README.md)의 **🛠️ 실습 과제** 4개를 **실제 Apache Airflow 2.9.3**으로 채점합니다.
README의 가상환경 설치(공식 constraints 사용)를 먼저 마치고 `week-06-airflow-core/` 폴더에서 실행합니다.

| 과제 | 수정할 레슨 파일 (기본 채점 대상) | 채점 명령 |
| --- | --- | --- |
| Level 1 - retries 3회 / 2분 간격 | `level-01-dag-basics/01_first_bash_python_dag.py` | `python exercises/check.py ex1` |
| Level 2 - `@task validate_data` 추가 | `level-02-taskflow-xcom/01_taskflow_etl_pipeline.py` | `python exercises/check.py ex2` |
| Level 3 - `@hourly` 구간 길이 계산 | `level-03-scheduling-backfill/01_logical_date_context.py` | `python exercises/check.py ex3` |
| Level 4 - Slack 알림 duration 필드 | `level-04-production-settings/02_sla_failure_callback.py` | `python exercises/check.py ex4` |

- 채점기는 임시 `AIRFLOW_HOME`(sqlite 메타DB)을 새로 만들어 쓰므로 기존 Airflow 환경을 건드리지 않습니다. 첫 실행은 `db migrate` 때문에 수십 초 걸립니다.
- DAG는 `DagBag`으로 파싱하고, ex1~ex3은 `dag.test()`로 실제 DagRun 1회를 실행합니다.
- 다른 파일 채점은 `--file 경로`, 전체 채점은 `--all`. 정답과 해설: [`solutions/`](./solutions), [`solutions/ANSWERS.md`](./solutions/ANSWERS.md)

## 채점 기준 요약

- **ex1**: `default_args`의 `retries == 3`, `retry_delay == timedelta(minutes=2)`가 모든 태스크에 적용되고 DAG 실행이 성공.
- **ex2**: `validate_data`가 extract와 transform 사이에 연결되고, `{"orders": [...]}` 형태를 유지하며 불량 주문(id 누락, amount 누락·숫자 아님·0 이하)을 제외. DAG 실행 성공.
- **ex3**: 스케줄의 data interval이 1시간이고, 태스크 로그에 구간 길이(예: `3600초`, `1:00:00`, `1시간`)를 출력.
- **ex4**: 실패 콜백 페이로드에 duration 필드가 있고, `ti.duration`이 아직 `None`인 시점에도 `start_date` 기준으로 소요 시간(초)을 계산.
