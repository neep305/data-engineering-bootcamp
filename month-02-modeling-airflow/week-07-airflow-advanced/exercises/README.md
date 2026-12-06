# Week 07 실습 과제 채점기 & 정답

[Week 07 README](../README.md)의 **🛠️ 실습 과제** 4개를 **실제 Apache Airflow 2.9.3**(docker/cncf 프로바이더 포함)으로 채점합니다.
README의 가상환경 설치를 먼저 마치고 `week-07-airflow-advanced/` 폴더에서 실행합니다.

| 과제 | 채점 대상 (기본값) | 채점 명령 |
| --- | --- | --- |
| Level 1 - 합류 태스크 trigger_rule | `level-01-branching-triggers/01_branch_python_operator.py` | `python exercises/check.py ex1` |
| Level 2 - `mode='reschedule'` 원리 (서술형) | `exercises/work/ex2_reschedule_answer.md` 작성 | `python exercises/check.py ex2` |
| Level 3 - YAML에 `ingest_inventory_hourly` 추가 | `level-03-dynamic-dags/pipeline_configs.yaml` | `python exercises/check.py ex3` |
| Level 4 - Pod 메모리 8Gi / 16Gi | `level-04-container-operators/02_k8s_pod_operator_spec.py` | `python exercises/check.py ex4` |

- 임시 `AIRFLOW_HOME`(sqlite)을 사용합니다. ex1·ex3은 `dag.test()`로 실제 실행하고, ex4는 실제 클러스터 없이 `DagBag` 파싱과 Pod 리소스 스펙만 확인합니다.
- ex1은 레슨 파일에 정답이 이미 반영되어 있어 바로 통과합니다. `trigger_rule`을 기본값(`all_success`)으로 바꿔 실패하는 것을 직접 확인해 보세요.
- ex2는 서술형이라 **자가 점검**(공백 제외 200자 이상 + 핵심 관점 키워드 포함 여부)만 합니다. [모범 답안](./solutions/ex2_reschedule_answer.md)과 비교하세요.
- 정답과 해설: [`solutions/`](./solutions), [`solutions/ANSWERS.md`](./solutions/ANSWERS.md)
