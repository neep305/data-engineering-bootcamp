# Week 07 실습 과제 해설

## Level 1 ([정답](./ex1_branch_python_operator.py))
- 분기에서 선택되지 않은 태스크는 SKIPPED가 되고, SKIPPED는 하위로 전파됩니다. 기본 `all_success`면 합류 태스크도 SKIPPED가 되어 집계가 실행되지 않습니다.
- `none_failed_min_one_success`는 "실패한 상위가 없고 최소 하나가 성공"이면 실행하므로 분기 합류 지점의 표준 선택입니다. 정리 작업처럼 실패해도 반드시 돌아야 하면 `all_done`을 씁니다.

## Level 2 ([모범 답안](./ex2_reschedule_answer.md))
poke는 대기 내내 워커 슬롯을 점유하고, reschedule은 확인할 때만 슬롯을 쓰고 `up_for_reschedule` 상태로 슬롯을 반납합니다. 대기가 길고 센서가 많을수록 reschedule(또는 Deferrable)이 유리합니다.

## Level 3 ([정답](./ex3_pipeline_configs.yaml))
팩토리 코드는 건드리지 않고 YAML 블록 하나만 추가하면 DAG가 4개가 됩니다. `dag_id` 중복, 잘못된 cron 식 같은 설정 오류는 DagBag import 오류로 드러나므로 CI에서 DagBag 테스트를 돌리는 것이 중요합니다.

## Level 4 ([정답](./ex4_k8s_pod_operator_spec.py))
- `requests`는 스케줄러가 노드를 고를 때 보장받는 양, `limits`는 넘으면 컨테이너가 OOMKilled 되는 상한입니다. `requests ≤ limits`를 지켜야 합니다.
- 메모리를 requests 8Gi / limits 16Gi로 두면 평소 8Gi 노드 여유만 있으면 배치되지만, 피크 때 16Gi를 넘으면 강제 종료됩니다. Spark 드라이버/익스큐터 메모리 설정(`spark.driver.memory` 등)이 limits보다 작아야 합니다.
