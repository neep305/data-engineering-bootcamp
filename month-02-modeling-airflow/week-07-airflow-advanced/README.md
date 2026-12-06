# 📂 Week 07: Airflow 고급 패턴 및 프로덕션 오케스트레이션 (Airflow Advanced)

> **💡 학습 가이드**  
> 복잡한 엔터프라이즈 환경에서 요구되는 **조건부 동적 분기, 크로스 DAG 센서, 동적 DAG 팩토리(Dynamic DAGs), 컨테이너 격리 실행(Docker/K8s)** 기법을 마스터합니다.  
> 본 가이드는 **조건부 분기 & TriggerRule(Level 1)**부터 **센서 & Deferrable Operator(Level 2)**, **YAML 기반 Dynamic DAG & Task Mapping(Level 3)**, **DockerOperator & K8sPodOperator 격리 설계(Level 4)**까지 단계별로 체계화되어 있습니다.  
> **모든 레벨에는 각각 3개씩, 총 12개의 실제 독립 실행 가능한 Python/YAML 스크립트 및 통합 검증 러너가 제공됩니다.**
> **✅ 본 주차의 모든 `.py` 파일은 진짜 Apache Airflow 2.9.3 객체(BranchPythonOperator/ShortCircuitOperator/FileSensor/ExternalTaskSensor/Deferrable/동적 DAG 팩토리/`.expand()`/DockerOperator/KubernetesPodOperator)이며 `DagBag` 파싱 오류 0건으로 검증되었습니다.**

---

## ⚙️ 실습 환경 설정 (Setup)

```bash
# 1) 가상환경 + Airflow(+프로바이더) 설치 (공식 constraints 필수)
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt \
  --constraint "https://raw.githubusercontent.com/apache/airflow/constraints-2.9.3/constraints-3.12.txt"

# 2) 임시 AIRFLOW_HOME + 메타DB
export AIRFLOW_HOME="$(pwd)/.airflow_home"
export AIRFLOW__CORE__LOAD_EXAMPLES=False
export AIRFLOW__CORE__DAGS_FOLDER="$(pwd)"      # week-07 루트
airflow db migrate

# 3) 파싱 오류 검증 + 동적 팩토리 DAG 등록 확인
airflow dags list-import-errors
airflow dags list | grep _pipeline   # 팩토리가 생성한 파이프라인 DAG 확인

# 4) 실제 동작 검증 (분기/트리거룰/태스크매핑)
airflow dags test branch_source_selection 2026-08-30    # 선택 경로 실행, 나머지 SKIPPED
airflow dags test trigger_rule_demo 2026-08-30           # 상위 실패에도 cleanup(all_done) 실행
airflow dags test dynamic_task_mapping_demo 2026-08-30    # .expand() 매핑 인스턴스 병렬 실행

# 5) 원클릭 통합 검증
python level-04-container-operators/03_production_advanced_runner.py
```

> 💡 **Level 4(Docker/K8s) 검증 방식:** DockerOperator/KubernetesPodOperator 는 실제 도커 데몬·K8s
> 클러스터가 있어야 라이브 실행됩니다. 본 커리큘럼에서는 **DAG 파싱 정합성(`DagBag` import 오류 0건 +
> 오퍼레이터 스펙 유효성)** 으로 검증합니다. 이는 클러스터 없이 컨테이너 오퍼레이터를 작성/리뷰하는
> 실무의 정당한 표준 방식입니다(라이브 실행이 아님을 명시).

---

## 🗺️ 학습 로드맵 & 실습 구성

```
[Level 1: 조건부 분기 & 실행 제어 (Branching & Trigger Rules)]
  ├─ 01_branch_python_operator.py    👉 BranchPythonOperator 런타임 조건부 경로 분기
  ├─ 02_short_circuit_skip.py        👉 ShortCircuitOperator 신규 데이터 유무 조기 차단
  └─ 03_trigger_rules_all_done.py    👉 none_failed_min_one_success 및 all_done 정리 규칙

[Level 2: 센서 & 비동기 이벤트 트리거 (Sensors & Deferrable)]
  ├─ 01_file_s3_sensor.py            👉 File / S3Key Sensor 폴링 및 SensorTimeout 방어
  ├─ 02_external_task_sensor.py      👉 ExternalTaskSensor 크로스 DAG 선후행 의존성 제어
  └─ 03_deferrable_operators.py      👉 Deferrable Operator / Triggerer 기반 워커 슬롯 0% 점유

[Level 3: 동적 DAG 및 가변 태스크 매핑 (Dynamic DAGs & Mapping)]
  ├─ 01_yaml_driven_dag_factory.py   👉 YAML 메타데이터 기반 Dynamic DAG Factory 패턴
  ├─ pipeline_configs.yaml           👉 소스/타겟/스케줄 메타데이터 설정 파일
  └─ 03_dynamic_task_mapping.py      👉 Airflow 2.3+ .expand() 기반 런타임 가변 태스크 병렬화

[Level 4: 컨테이너 기반 격리 실행 (Docker & Kubernetes)]
  ├─ 01_docker_operator_dag.py       👉 DockerOperator 소켓 연동 및 패키지 충돌 완벽 격리
  ├─ 02_k8s_pod_operator_spec.py    👉 KubernetesPodOperator CPU/메모리 Limits 및 파드 스케일링
  └─ 03_production_advanced_runner.py👉 Week 07 전체 실습 자동화 마스터 검증 러너
```

---

## 🟢 Level 1: 조건부 분기 & 실행 제어

런타임 데이터 상태에 따라 실행 경로를 동적으로 선택하고 불필요한 연산을 스킵합니다.

* 📄 [01_branch_python_operator.py](./level-01-branching-triggers/01_branch_python_operator.py)
* 📄 [02_short_circuit_skip.py](./level-01-branching-triggers/02_short_circuit_skip.py)
* 📄 [03_trigger_rules_all_done.py](./level-01-branching-triggers/03_trigger_rules_all_done.py)

---

## 🟡 Level 2: 센서 & 비동기 이벤트 트리거

외부 파일 수신이나 상위 DAG의 완료를 효율적으로 대기하는 센서 아키텍처를 학습합니다.

* 📄 [01_file_s3_sensor.py](./level-02-sensors-events/01_file_s3_sensor.py)
* 📄 [02_external_task_sensor.py](./level-02-sensors-events/02_external_task_sensor.py)
* 📄 [03_deferrable_operators.py](./level-02-sensors-events/03_deferrable_operators.py)

---

## 🟠 Level 3: 동적 DAG 및 가변 태스크 매핑

수십 개의 유사 파이프라인을 복사-붙여넣기 없이 단일 팩토리 코드로 대량 생성하고 런타임에 태스크를 동적으로 확장합니다.

* 📄 [01_yaml_driven_dag_factory.py](./level-03-dynamic-dags/01_yaml_driven_dag_factory.py)
* 📄 [pipeline_configs.yaml](./level-03-dynamic-dags/pipeline_configs.yaml)
* 📄 [03_dynamic_task_mapping.py](./level-03-dynamic-dags/03_dynamic_task_mapping.py)

---

## 🔴 Level 4: 컨테이너 기반 격리 실행

무거운 머신러닝 라이브러리나 특정 C 의존성을 갖는 작업을 독립된 컨테이너/파드로 안전하게 실행합니다.

* 📄 [01_docker_operator_dag.py](./level-04-container-operators/01_docker_operator_dag.py)
* 📄 [02_k8s_pod_operator_spec.py](./level-04-container-operators/02_k8s_pod_operator_spec.py)
* 📄 [03_production_advanced_runner.py](./level-04-container-operators/03_production_advanced_runner.py)
* 🚀 **통합 실행:** `python level-04-container-operators/03_production_advanced_runner.py`

---

## 🛠️ 실습 과제

> ✅ **자동 채점 & 정답:** 과제를 풀고 [`exercises/check.py`](./exercises/README.md)로 채점하세요. 정답과 해설은 [`exercises/solutions/`](./exercises/solutions/ANSWERS.md)에 있습니다.

1. **[Level 1 과제]** [01_branch_python_operator.py](./level-01-branching-triggers/01_branch_python_operator.py)에서 분기된 태스크들이 합류하는 최종 `aggregate_results` 태스크의 `trigger_rule`을 `none_failed_min_one_success`로 설정하고 정상 실행을 확인하세요.
2. **[Level 2 과제]** [01_file_s3_sensor.py](./level-02-sensors-events/01_file_s3_sensor.py)에 `mode='reschedule'` 옵션을 추가했을 때 워커 슬롯이 어떻게 관리되는지 원리를 설명하세요.
3. **[Level 3 과제]** [pipeline_configs.yaml](./level-03-dynamic-dags/pipeline_configs.yaml)에 새로운 파이프라인 `ingest_inventory_hourly`를 추가하고 [01_yaml_driven_dag_factory.py](./level-03-dynamic-dags/01_yaml_driven_dag_factory.py)를 실행하여 4개의 DAG가 정상 등록되는지 확인하세요.
4. **[Level 4 과제]** [02_k8s_pod_operator_spec.py](./level-04-container-operators/02_k8s_pod_operator_spec.py)에서 메모리 요청량(requests)과 한계량(limits)을 8Gi / 16Gi로 늘려 대용량 처리에 적합하도록 스펙을 조정하세요.

---

## 🎯 기술 면접 & 실무 Q&A

* **Q: Airflow Sensor를 사용할 때 `mode='poke'`와 `mode='reschedule'`의 차이 및 Deferrable Operator의 장점은?**
  * **A:** `mode='poke'`는 센서 조건이 만족될 때까지 워커의 슬롯(스레드/프로세스)을 계속 점유한 상태로 sleep하므로, 여러 센서가 동시에 돌면 실제 ETL을 실행할 워커 슬롯이 고갈되는 **Worker Starvation**이 발생합니다. `mode='reschedule'`은 대기 시간 동안 슬롯을 반납하여 다른 태스크에 양보합니다. 나아가 **Deferrable Operator**는 비동기 이벤트 루프 기반의 Triggerer 데몬에 I/O 대기를 전담시켜 **단 1개의 Triggerer 프로세스로 수천 개의 센서를 워커 슬롯 점유율 0%로 대기**시킬 수 있어 리소스 효율을 극대화합니다.
* **Q: Dynamic DAG Generation(동적 DAG 생성) 시 주의해야 할 스케줄러 부하 이슈는 무엇인가요?**
  * **A:** Airflow 스케줄러는 DAG 폴더의 파이썬 파일들을 수 초마다 지속적으로 파싱(`dagbag.process_file()`)합니다. 만약 동적 DAG 생성 코드 내부에서 외부 REST API를 호출하거나 DB 쿼리를 매 파싱 주기마다 날리면 스케줄러에 엄청난 지연(Dag Processing Lag)이 발생합니다. 따라서 동적 DAG 생성 시 **외부 DB 호출을 절대 피하고, 로컬 YAML/JSON 정적 설정 파일 읽기만 수행**해야 합니다.
