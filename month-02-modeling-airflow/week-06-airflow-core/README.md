# 📂 Week 06: Apache Airflow 기초 및 핵심 DAG 엔진 (Airflow Core)

> **💡 학습 가이드**  
> 데이터 엔지니어링 파이프라인의 표준 오케스트레이터인 **Apache Airflow**의 기본 아키텍처와 DAG 작성 모범 패턴을 익힙니다.  
> 본 가이드는 **기본 DAG & 오퍼레이터 구조(Level 1)**부터 **TaskFlow API & XCom 데이터 교환(Level 2)**, **스케줄링, Logical Date & Backfill(Level 3)**, **Connection/Variable 보안 & 장애 알림 콜백(Level 4)**까지 단계별로 체계화되어 있습니다.  
> **모든 레벨에는 각각 3개씩, 총 12개의 실제 독립 실행 가능한 Python 스크립트 및 통합 검증 러너가 제공됩니다.**
> **✅ 본 주차의 모든 `.py` 파일은 시뮬레이션이 아닌 진짜 Apache Airflow 2.9.3 DAG/Operator/TaskFlow 객체이며, `DagBag` 파싱 오류 0건으로 검증되었습니다.**

---

## ⚙️ 실습 환경 설정 (Setup)

Airflow DAG는 유효한 `DAG`/`Operator`/`@task` 파이썬 객체로 선언되는 순간 "진짜"입니다. 스케줄러/웹서버 없이도 아래처럼 로컬 sqlite 백엔드만으로 파싱·단위 실행을 검증할 수 있습니다.

```bash
# 1) 격리된 가상환경 + Airflow 설치 (공식 constraints 필수)
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt \
  --constraint "https://raw.githubusercontent.com/apache/airflow/constraints-2.9.3/constraints-3.12.txt"

# 2) 임시 AIRFLOW_HOME 지정 + 메타DB 부트스트랩 (sqlite, 수 초)
export AIRFLOW_HOME="$(pwd)/.airflow_home"
export AIRFLOW__CORE__LOAD_EXAMPLES=False
export AIRFLOW__CORE__DAGS_FOLDER="$(pwd)"      # week-06 루트를 DAG 폴더로
airflow db migrate

# 3) 전체 DAG 파싱 오류 검증 (0건이어야 정상)
airflow dags list-import-errors
airflow dags list

# 4) 단일 태스크 격리 실행 / 전체 DAG 1회 실행
airflow tasks test logical_date_context render_incremental_sql 2026-08-30
airflow dags test  taskflow_api_demo 2026-08-30          # XCom 자동 전달 확인
airflow dags backfill -s 2026-08-01 -e 2026-08-04 catchup_backfill_demo  # 백필

# 5) 원클릭 통합 검증 (실제 airflow CLI 호출)
python level-04-production-settings/03_standalone_airflow_runner.py
```

> 💡 `airflow tasks test`는 개별 태스크만 격리 실행하므로 태스크 간 XCom은 보이지 않습니다.
> 태스크 간 XCom 전달을 확인하려면 하나의 DagRun을 통째로 실행하는 `airflow dags test`를 사용하세요.

---

## 🗺️ 학습 로드맵 & 실습 구성

```
[Level 1: DAG 기초 & 핵심 오퍼레이터 (DAG Basics)]
  ├─ 01_first_bash_python_dag.py     👉 기본 DAG 선언, BashOperator & PythonOperator
  ├─ 02_task_dependencies_bitshift.py 👉 비트시프트 연산자(>>, <<) 기반 Fan-out/Fan-in 병렬 의존성
  └─ 03_airflow_test_simulator.py    👉 airflow tasks test CLI 격리 디버깅 원리 시뮬레이터

[Level 2: TaskFlow API & XCom 데이터 공유 (TaskFlow & XCom)]
  ├─ 01_taskflow_etl_pipeline.py     👉 Airflow 2.0+ @dag 및 @task 데코레이터 기반 현대적 ETL
  ├─ 02_explicit_xcom_push_pull.py   👉 TaskInstance(ti) 기반 명시적 xcom_push / xcom_pull
  └─ 03_xcom_backend_mock_runner.py  👉 Custom S3 XCom Backend를 활용한 대용량 데이터 전송 최적화

[Level 3: 스케줄링 & 실행 날짜 컨텍스트 (Scheduling & Backfill)]
  ├─ 01_logical_date_context.py      👉 Logical Date (ds) vs Data Interval Start/End 멱등 쿼리 주입
  ├─ 02_catchup_and_backfill.py      👉 catchup=False 안전 설정 및 CLI Backfill 실행 전략
  └─ 03_cron_interval_simulator.py   👉 Cron 표현식 및 프리셋(@daily, @hourly) 실행 주기 계산기

[Level 4: 프로덕션 환경설정 & 알림 (Production & Alerting)]
  ├─ 01_connections_and_variables.py 👉 Connection & Variable 암호화 및 AIRFLOW_VAR_ 환경변수 오버라이드
  ├─ 02_sla_failure_callback.py      👉 on_failure_callback 기반 실시간 Slack Webhook 장애 알림
  └─ 03_standalone_airflow_runner.py 👉 전체 Level 1~4 실습 자동화 마스터 러너
```

---

## 🟢 Level 1: DAG 기초 & 핵심 오퍼레이터

Airflow의 핵심 객체인 DAG와 기본 오퍼레이터를 사용해 파이프라인 그래프를 구성합니다.

### 📚 핵심 개념
1. **DAG (Directed Acyclic Graph):** 순환하지 않는 유향 그래프로 태스크의 실행 순서와 의존성을 정의.
2. **비트시프트 의존성 (`>>`, `<<`):** `task1 >> [task2, task3] >> task4` 형태로 직관적인 병렬/직렬 흐름 구성.
3. **Task Testing:** 스케줄러 기동 없이 `airflow tasks test <dag_id> <task_id> <date>`로 단일 태스크만 즉시 디버깅.

* 📄 [01_first_bash_python_dag.py](./level-01-dag-basics/01_first_bash_python_dag.py)
* 📄 [02_task_dependencies_bitshift.py](./level-01-dag-basics/02_task_dependencies_bitshift.py)
* 📄 [03_airflow_test_simulator.py](./level-01-dag-basics/03_airflow_test_simulator.py)

---

## 🟡 Level 2: TaskFlow API & XCom 데이터 공유

Airflow 2.0의 현대적 문법인 TaskFlow API와 태스크 간 소량 메타데이터를 주고받는 XCom 메커니즘을 익힙니다.

### 📚 핵심 개념
1. **TaskFlow API (`@dag`, `@task`):** 파이썬 함수에 데코레이터를 붙여 간결하게 태스크를 선언하고, 반환값과 인자로 의존성을 자동 연결.
2. **XCom (Cross-Communication):** 태스크 간의 상태값, S3 경로, 처리 건수 등 가벼운 메타데이터 공유.
3. **Custom XCom Backend:** 대용량 데이터 전달 시 메타 DB 부하를 막기 위해 S3/GCS에 실제 데이터를 저장하고 포인터 URI만 전달.

* 📄 [01_taskflow_etl_pipeline.py](./level-02-taskflow-xcom/01_taskflow_etl_pipeline.py)
* 📄 [02_explicit_xcom_push_pull.py](./level-02-taskflow-xcom/02_explicit_xcom_push_pull.py)
* 📄 [03_xcom_backend_mock_runner.py](./level-02-taskflow-xcom/03_xcom_backend_mock_runner.py)

---

## 🟠 Level 3: 스케줄링 & 실행 날짜 컨텍스트

Airflow 스케줄러의 시간 개념과 과거 데이터 복구(Backfill) 표준을 학습합니다.

### 📚 핵심 개념
1. **Data Interval Start / End:** Airflow의 배치 실행 시점은 해당 데이터 구간이 끝나는 시점(`data_interval_end`)에 트리거됨.
2. **`catchup=False` 원칙:** DAG 신규 배포 시 과거 기간의 모든 DagRun이 한꺼번에 폭주 실행되는 현상 차단.
3. **CLI Backfill:** 필요한 과거 특정 기간만 `airflow dags backfill -s <start> -e <end>` 명령어로 안전하게 실행.

* 📄 [01_logical_date_context.py](./level-03-scheduling-backfill/01_logical_date_context.py)
* 📄 [02_catchup_and_backfill.py](./level-03-scheduling-backfill/02_catchup_and_backfill.py)
* 📄 [03_cron_interval_simulator.py](./level-03-scheduling-backfill/03_cron_interval_simulator.py)

---

## 🔴 Level 4: 프로덕션 환경설정 & 알림

엔터프라이즈 환경에서의 비밀정보 관리와 장애 모니터링 체계를 구축합니다.

### 📚 핵심 개념
1. **Connection & Variable 관리:** DB 패스워드 및 API Key를 소스 코드에 하드코딩하지 않고 Airflow 메타스토어 또는 환경변수(`AIRFLOW_VAR_...`)로 주입.
2. **`on_failure_callback`:** 파이프라인 에러 발생 시 즉시 태스크 로그 링크와 에러 원인을 포함한 Slack 웹훅 발송.

* 📄 [01_connections_and_variables.py](./level-04-production-settings/01_connections_and_variables.py)
* 📄 [02_sla_failure_callback.py](./level-04-production-settings/02_sla_failure_callback.py)
* 📄 [03_standalone_airflow_runner.py](./level-04-production-settings/03_standalone_airflow_runner.py)
* 🚀 **통합 실행:** `python level-04-production-settings/03_standalone_airflow_runner.py`

---

## 🛠️ 실습 과제

> ✅ **자동 채점 & 정답:** 과제를 풀고 [`exercises/check.py`](./exercises/README.md)로 채점하세요. 정답과 해설은 [`exercises/solutions/`](./exercises/solutions/ANSWERS.md)에 있습니다.

1. **[Level 1 과제]** [01_first_bash_python_dag.py](./level-01-dag-basics/01_first_bash_python_dag.py)에 재시도 횟수(`retries: 3`)와 재시도 간격(`retry_delay: 2분`)을 설정하고 파이프라인을 실행하세요.
2. **[Level 2 과제]** [01_taskflow_etl_pipeline.py](./level-02-taskflow-xcom/01_taskflow_etl_pipeline.py)에 불량 데이터를 사전에 걸러내는 `@task def validate_data()` 단계를 추가하세요.
3. **[Level 3 과제]** [01_logical_date_context.py](./level-03-scheduling-backfill/01_logical_date_context.py)를 실행하여 1시간 주기 배치(`schedule="@hourly"`)일 때 `data_interval_start`와 `data_interval_end`의 차이를 계산하세요.
4. **[Level 4 과제]** [02_sla_failure_callback.py](./level-04-production-settings/02_sla_failure_callback.py)의 Slack 알림 JSON에 실행 소요 시간(duration) 필드를 추가하세요.

---

## 🎯 기술 면접 & 실무 Q&A

* **Q: Airflow DAG에서 `catchup=False`를 반드시 설정해야 하는 이유는 무엇인가요?**
  * **A:** 기본값인 `catchup=True`로 설정된 상태에서 `start_date`가 과거(예: 1년 전)로 지정된 DAG를 배포하면, 스케줄러가 과거 1년 치의 모든 미실행 DagRun을 한꺼번에 동시에 생성하고 트리거합니다. 이로 인해 워커 리소스 고갈, 외부 API Rate Limit 초과, DB 락 경합 등 대형 장애가 발생합니다. 따라서 `catchup=False`로 최신 주기만 돌리고, 과거 데이터는 CLI 백필 명령어로 통제 실행해야 합니다.
* **Q: XCom에 Pandas DataFrame이나 대용량 데이터를 직접 push하면 안 되는 이유는?**
  * **A:** XCom 데이터는 Airflow의 메타데이터 데이터베이스(PostgreSQL/MySQL)의 `xcom` 테이블에 직렬화되어 저장됩니다. 대용량 데이터를 넣으면 메타 DB의 스토리지 급증, 쿼리 성능 저하, 웹 UI 렌더링 지연이 발생합니다. 대용량 데이터는 S3/GCS에 Parquet/CSV로 저장하고 XCom에는 **파일 경로(S3 URI)나 메타데이터만 전달**해야 합니다.
