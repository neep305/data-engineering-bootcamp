# Week 08 실습 과제 채점기 & 정답

[Week 08 README](../README.md)의 **🛠️ 실습 과제** 4개를 자동으로 채점합니다. `week-08-batch-pipeline-mission/` 폴더에서 실행합니다.
ex1~ex3은 표준 라이브러리만, ex4는 README의 Airflow 2.9.3 가상환경이 필요합니다.

| 과제 | 수정할 레슨 파일 (기본 채점 대상) | 채점 명령 |
| --- | --- | --- |
| Level 1 - timestamp 포맷 정규식 | `level-01-staging-validation/02_schema_validator.py` | `python exercises/check.py ex1` |
| Level 2 - phone_number 변경 시 새 버전 | `level-02-incremental-mart/01_dim_customer_scd2_loader.py` | `python exercises/check.py ex2` |
| Level 3 - 참조 무결성 룰 | `level-03-quality-monitoring/01_null_and_range_checker.py` | `python exercises/check.py ex3` |
| Level 4 - 종합 미션 E2E + 감사 로그 | `level-04-production-e2e/dags/month2_production_batch_dag.py` | `python exercises/check.py ex4` |

- **ex4 기본 모드**: 임시 `AIRFLOW_HOME` + 임시 SQLite DW(`MONTH2_SQLITE`)로 실제 DAG를 `dag.test()` 실행하고 `pipeline_audit_log`에 SUCCESS 기록과 적재 건수를 확인합니다.
- **ex4 PostgreSQL 모드**: `python exercises/check.py ex4 --postgres`는 Docker로 PostgreSQL(5435)을 띄우는 `run_e2e_mission.sh`를 그대로 실행합니다. 끝나면 `docker compose -p airflow_month2 down`으로 정리하세요.
- Airflow 없이 ex1~ex3만 채점: `python exercises/check.py --all --skip-airflow`
- 정답과 해설: [`solutions/`](./solutions), [`solutions/ANSWERS.md`](./solutions/ANSWERS.md)

## 채점 기준 요약

- **ex1**: 8가지 timestamp 케이스(공백 구분자, `/` 구분자, 초 누락, 순서 오류, `Z` 접미사, 필드 누락 등)를 정확히 통과/격리. 달력에 없는 날짜(2026-02-30)까지 거르면 보너스로 표시합니다.
- **ex2**: `dim_customer_mart`에 `phone_number` 컬럼이 있고, 번호만 바뀌어도 이전 버전을 마감하고 새 버전을 발급. 같은 데이터 재적재는 새 버전 없음(멱등), `phone_number` 키가 없는 기존 입력도 동작, tier 변경 기능 유지.
- **ex3**: `check_referential_integrity(conn, fact_table="fact_daily_sales", dim_table="dim_user_scd2", key="user_sk")` 함수를 추가합니다. 고아 키(차원에 없는 값, NULL)가 있으면 건수를 담은 `AssertionError`, 없으면 통과.
- **ex4**: DAG 전체 태스크 success, `pipeline_audit_log` 최신 행이 SUCCESS이고 `total_records`가 fact 적재 건수와 같음.
