# 레포 자동 검증 (Month 1-2, Month 3 Week 12)

레슨 러너와 실습 과제 채점기(`exercises/check.py`)를 pytest로 감싸 한 번에 검증합니다.
GitHub Actions 워크플로우([`.github/workflows/curriculum-checks.yml`](../.github/workflows/curriculum-checks.yml))가 같은 테스트를 실행합니다.

## 실행 방법 (레포 루트에서)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r tests/requirements.txt

# 1) 기본: SQL/Python/Bash 러너 + Docker 정적 검사 + 과제 정답 검증 (Airflow, Docker 불필요)
pytest -m "not airflow"

# 2) Airflow 주차(Weeks 06-08): Python 3.12 가상환경에 Airflow 2.9.3 설치 후
pip install "apache-airflow==2.9.3" "apache-airflow-providers-docker==3.12.2" \
  "apache-airflow-providers-cncf-kubernetes==8.3.3" psycopg2-binary \
  --constraint "https://raw.githubusercontent.com/apache/airflow/constraints-2.9.3/constraints-3.12.txt"
pytest -m airflow

# 3) Docker 실행 검사(Week 04, 수 분 소요, 기본 제외)
pytest -m docker

# 4) dbt + DuckDB 주차(Week 12 Level 2-3): Docker/클라우드 계정 불필요
pip install -r month-03-cloud-dw-dbt/week-12-cloud-elt-mission/level-03-observability-freshness/requirements.txt
pytest -m dbt
```

## 범위와 한계

| 구분 | 무엇을 확인하나 | 검증 유형 |
| --- | --- | --- |
| Week 01, 05 SQL 러너 | 각 레벨 `run.py`가 오류 없이 끝까지 실행 | 인메모리 SQLite (PostgreSQL 호환성은 미보장) |
| Week 02 Python 스크립트 | 레벨별 스크립트 전체 실행 + 기존 단위 테스트 | 로컬 실행 (Level 3 HTTP 실습은 네트워크 실패 시 대체 경로) |
| Week 03 Bash 스크립트 | 문법 검사(`bash -n`) + 임시 폴더에서 전체 실행 | 로컬 실행 (`01_db_backup_pipeline.sh`는 `sqlite3` CLI 필요) |
| Week 04 Docker | 기본: Dockerfile·compose·셸 정적 검사 / `-m docker`: 컨테이너 실제 실행 | 정적 검사 / 컨테이너 실행 |
| Week 06-07 Airflow | 주차 폴더 DagBag import 오류 0건 + 주요 DAG `dag.test()` 실제 실행 | 실제 Airflow 2.9.3 (센서·Docker·K8s 오퍼레이터 DAG는 파싱만) |
| Week 08 | Level 1-3 러너 + Level 4 DAG를 SQLite DW로 `dag.test()` 실행 | 실제 Airflow + SQLite (PostgreSQL 경로는 `exercises/check.py ex4 --postgres`) |
| Week 12 Level 2-3 (dbt) | Level 2 `dbt seed/run` 마트 빌드 + Level 3 `run.py` 4개 시나리오(freshness pass/warn/error, 스키마 드리프트 → 모델 계약 위반)의 기대 판정 + Prometheus 지표 파일 형식 | 실제 dbt-core + dbt-duckdb (Level 3 Grafana/Prometheus 스택은 CI 미포함) |
| 실습 과제 정답 | 각 주차 `exercises/check.py --all --solutions`가 통과 = 정답 파일과 채점기가 서로 맞는지 | 채점기 자체 검증 |

- 학습자가 레슨 파일을 수정해도 이 테스트는 깨지지 않도록 "러너가 끝까지 실행되는지"와 "채점기가 정답에 대해 통과하는지"만 봅니다. 내 풀이 채점은 각 주차의 `exercises/README.md`를 참고하세요.
- **Week 10(BigQuery/Snowflake 실계정 필요)** 처럼 클라우드 계정이 필요한 주차는 CI에 넣지 않습니다. Month 3 이후로 범위를 넓힐 때도 제외 목록을 유지하세요.
