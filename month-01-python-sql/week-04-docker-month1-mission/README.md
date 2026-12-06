# 📂 Week 04: Docker Containerization & Month 1 종합 미션

> **💡 학습 가이드**  
> 데이터 엔지니어링 실무에서 컨테이너 기술은 **"내 로컬에서는 잘 되는데 서버에서는 왜 안 되지?"**라는 환경 불일치 문제를 근본적으로 해결하고, **독립된 DB/ETL 실행 환경 격리, 무중단 배포, 리소스 최적화**를 달성하는 핵심 기반 기술입니다.  
> 본 문서는 **Docker 기본 컨테이너 생명주기(Level 1)**부터 **Dockerfile 최적화 & Multi-stage Build(Level 2)**, **Docker Compose 다중 서비스 오케스트레이션(Level 3)**, 그리고 **외부 API 수집부터 PostgreSQL DW 멱등 적재 및 감사 로그까지 완성하는 Month 1 프로덕션 파이프라인 미션(Level 4)**까지 난이도별 4단계로 구성되어 있습니다.  
> **모든 레벨에는 각각 3개씩, 총 12개의 실제 동작하는 독립 실행 실습 프로젝트 및 스크립트가 제공됩니다.**

---

## 🗺️ 학습 로드맵 & 실습 구성

```
[Level 1: Docker 기초 & 컨테이너 생명주기 (Docker Basics)]
  ├─ 01_container_lifecycle.sh  👉 컨테이너 기동(-d), 포트 포워딩(-p), 환경변수(-e), 로그 확인(logs), 안전 삭제(rm)
  ├─ 02_dockerfile_build/       👉 경량 Python 기반 단일 Dockerfile 빌드 및 .dockerignore 적용
  └─ 03_volume_persistence.sh   👉 Named Volume & Host Bind Mount(-v)를 활용한 데이터 영속성 보존 실습

[Level 2: Dockerfile 최적화 & 이미지 빌드 엔지니어링]
  ├─ 01_multistage_build/       👉 Builder(C 컴파일러) vs Runner(초경량 런타임) Multi-stage 빌드로 용량/보안 최적화
  ├─ 02_layer_caching/          👉 의존성(requirements.txt) 우선 복사를 통한 Docker Layer Caching 벤치마크
  └─ 03_non_root_security/      👉 비특권 시스템 계정(USER appuser:UID 10001) 기반 보안 컨테이너 구성

[Level 3: Docker Compose & 다중 서비스 오케스트레이션]
  ├─ 01_db_admin_stack/         👉 PostgreSQL + Adminer 스택, Healthcheck 연동 및 브릿지 네트워크 격리
  ├─ 02_etl_db_pipeline/        👉 DB 준비 대기(condition: service_healthy) 후 실행되는 Python ETL 배치 파이프라인
  └─ 03_redis_worker_queue/     👉 Redis 메시지 브로커 기반 Producer - Worker 비동기 분산 작업 큐 시스템

[Level 4: Month 1 종합 DataOps 미션 & 프로덕션 파이프라인]
  ├─ 01_resilient_api_ingest/   👉 외부 API 수집 + 지수 백오프(Exponential Backoff) 재시도 + Pydantic 스키마 검증
  ├─ 02_db_idempotent_upsert/   👉 데이터 웨어하우스 멱등 적재(ON CONFLICT DO UPDATE) & 파이프라인 감사 로그(Audit Log)
  └─ 03_full_month1_pipeline/   👉 [Month 1 종합 미션] Multi-stage ETL + PostgreSQL DW + E2E 자동화 검증 프로젝트
```

---

## 🟢 Level 1: Docker 기초 & 컨테이너 생명주기 (Docker Basics)

Docker CLI의 기본 메커니즘을 이해하고, 컨테이너 실행, 포트 매핑, 환경변수 주입 및 볼륨을 통한 데이터 영속성을 익힙니다.

### 📚 핵심 개념
1. **컨테이너 생명주기 (Lifecycle):** 이미지 다운로드(`pull`) ➔ 백그라운드 실행(`run -d`) ➔ 상태 점검(`ps`) ➔ 컨테이너 내부 실행(`exec`) ➔ 중지/삭제(`stop` / `rm`).
2. **단일 Dockerfile 빌드:** 기본 베이스 이미지 선정(`FROM python:3.11-alpine`), 작업 디렉토리 지정(`WORKDIR`), `.dockerignore`를 통한 빌드 컨텍스트 경량화.
3. **데이터 영속성 (Persistence):** 컨테이너는 기본적으로 무상태(Stateless)이므로 삭제 시 내부 데이터가 소멸합니다. 이를 방지하기 위해 **Named Volume**이나 **Host Bind Mount**(`-v /host:/container`)를 사용합니다.

### 🛠️ 실습 파일 목록 (3개)
* 📄 [01_container_lifecycle.sh](./level-01-docker-basics/01_container_lifecycle.sh)
  * **설명:** Nginx 웹서버를 포트 포워딩(`8888:80`) 및 환경변수 주입과 함께 기동하고, `exec`, `logs`, `stop`, `rm` 생명주기를 자동으로 실습합니다.
  * **실행:** `bash ./level-01-docker-basics/01_container_lifecycle.sh`
* 📁 [02_dockerfile_build](./level-01-docker-basics/02_dockerfile_build)
  * **설명:** Alpine 기반 Python 데이터 파싱 앱의 `Dockerfile`, `app.py`, `.dockerignore`를 작성하고 빌드하여 실행합니다.
  * **실행:** `bash ./level-01-docker-basics/02_dockerfile_build/run.sh`
* 📄 [03_volume_persistence.sh](./level-01-docker-basics/03_volume_persistence.sh)
  * **설명:** Named Volume에 데이터를 저장한 뒤 첫 번째 컨테이너를 강제 삭제해도, 두 번째 컨테이너에서 데이터가 영구 보존됨을 검증합니다.
  * **실행:** `bash ./level-01-docker-basics/03_volume_persistence.sh`

---

## 🟡 Level 2: Dockerfile 최적화 & 이미지 빌드 엔지니어링

프로덕션 환경 배포를 위한 이미지 크기 최소화, 빌드 캐시 극대화, 비특권 보안 계정 설정을 다룹니다.

### 📚 핵심 개념
1. **Multi-Stage Build:**
   * **Stage 1 (Builder):** `gcc`, `libpq-dev`, `build-essential` 등 무거운 컴파일 도구로 Python 휠 패키지 빌드.
   * **Stage 2 (Runner):** 빌드 산출물(`/root/.local`)만 복사하고 컴파일 도구를 완전히 배제하여 이미지 크기를 수백 MB 이상 감량하고 공격 표면(Attack Surface)을 최소화.
2. **레이어 캐싱 (Layer Caching):** 변경이 거의 없는 `requirements.txt` 복사 및 `pip install` 명령을 상단에 두고, 빈번히 수정되는 애플리케이션 코드를 하단에 배치하여 빌드 시간을 단축(수 초 이내).
3. **Non-Root 보안 원칙:** 컨테이너 내부 프로세스가 `root(UID=0)`로 동작할 경우 발생할 수 있는 컨테이너 탈옥(Container Breakout) 취약점을 방지하기 위해 전용 사용자(`USER appuser`)를 생성하여 실행.

### 🛠️ 실습 파일 목록 (3개)
* 📁 [01_multistage_build](./level-02-dockerfile-optimization/01_multistage_build)
  * **설명:** `psycopg2`, `pydantic` 등 C 의존성 라이브러리를 Multi-stage Build로 컴파일하여 초경량 런타임 이미지를 생성합니다.
  * **실행:** `bash ./level-02-dockerfile-optimization/01_multistage_build/run.sh`
* 📁 [02_layer_caching](./level-02-dockerfile-optimization/02_layer_caching)
  * **설명:** 비효율적인 Dockerfile과 캐시 최적화 Dockerfile의 빌드 속도를 벤치마크하고 `CACHED` 레이어의 동작 원리를 확인합니다.
  * **실행:** `bash ./level-02-dockerfile-optimization/02_layer_caching/benchmark.sh`
* 📁 [03_non_root_security](./level-02-dockerfile-optimization/03_non_root_security)
  * **설명:** UID 10001 비특권 일반 사용자로 컨테이너를 실행하고, 내부 감사 스크립트로 UID/GID 보안 상태를 점검합니다.
  * **실행:** `bash ./level-02-dockerfile-optimization/03_non_root_security/run.sh`

---

## 🟠 Level 3: Docker Compose & 다중 서비스 오케스트레이션

데이터베이스, 웹 UI, 배치 처리기, 메시지 큐 등 상호 의존성을 갖는 다중 컨테이너를 코드로 정의하고 관리합니다.

### 📚 핵심 개념
1. **서비스 의존성 제어 (`depends_on` + `healthcheck`):**
   * 단순 `depends_on`은 컨테이너가 시작(Start)된 것만 보장하며 포트 수신 준비 여부를 알 수 없습니다.
   * `healthcheck`(`pg_isready`)와 `condition: service_healthy`를 조합하여 데이터베이스가 완전히 준비된 후 ETL 작업을 안전하게 트리거합니다.
2. **독립 가상 네트워크 (Bridge Network):** 컨테이너 간의 서비스 이름을 DNS 도메인(예: `host: dw_postgres`)처럼 사용하여 호스트 포트 충돌 없이 안전하게 통신합니다.
3. **분산 비동기 처리 큐 (Producer - Worker):** Redis 기반 작업 큐를 활용해 데이터를 수집하는 Producer와 처리하는 Worker 컨테이너를 분리하여 확장성(Scalability)을 확보합니다.

### 🛠️ 실습 파일 목록 (3개)
* 📁 [01_db_admin_stack](./level-03-compose-orchestration/01_db_admin_stack)
  * **설명:** PostgreSQL 15 + Adminer 웹 UI 스택을 구축하고, 초기 DDL 실행 및 Healthcheck 통과 후 쿼리를 검증합니다.
  * **실행:** `bash ./level-03-compose-orchestration/01_db_admin_stack/run.sh`
* 📁 [02_etl_db_pipeline](./level-03-compose-orchestration/02_etl_db_pipeline)
  * **설명:** PostgreSQL이 Healthy 상태가 되면 Python ETL 컨테이너가 자동으로 기동하여 집계 테이블을 생성하고 데이터를 UPSERT 적재합니다.
  * **실행:** `bash ./level-03-compose-orchestration/02_etl_db_pipeline/run.sh`
* 📁 [03_redis_worker_queue](./level-03-compose-orchestration/03_redis_worker_queue)
  * **설명:** Redis 브로커를 중심으로 Producer 컨테이너가 ETL 태스크를 푸시하고 Worker 컨테이너가 팝하여 처리하는 비동기 파이프라인을 구축합니다.
  * **실행:** `bash ./level-03-compose-orchestration/03_redis_worker_queue/run.sh`

---

## 🔴 Level 4: Month 1 종합 DataOps 미션 & 프로덕션 파이프라인

1개월 차(Python + SQL + Linux + Docker)에서 학습한 모든 역량을 결합하여, 실제 프로덕션 수준의 탄력적인 데이터 파이프라인을 완성합니다.

### 📚 핵심 개념
1. **탄력적 API 수집 (Exponential Backoff & Schema Validation):**
   * 네트워크 지연, 5xx 서버 에러, Rate Limit에 대응하기 위해 지수 백오프(`2^n` 지연) 재시도를 적용.
   * `Pydantic` 모델을 통해 수신된 JSON 데이터의 결측치, 음수 값, 비정상 문자열을 사전에 엄격히 필터링.
2. **멱등적 데이터 적재 (Idempotent UPSERT):**
   * 동일한 배치가 여러 번 재실행되어도 데이터 중복이나 누적이 발생하지 않도록 `ON CONFLICT (symbol, batch_date) DO UPDATE` 적용.
3. **파이프라인 감사 및 DataOps (Audit Logging):**
   * 배치 실행 ID(`run_id`), 수집 건수, 유효 건수, 적재 건수, 처리 소요 시간(`duration_ms`), 성공/실패 상태를 `pipeline_execution_audit` 테이블에 기록하여 완벽한 모니터링 체계 구축.

### 🛠️ 실습 파일 목록 (3개)
* 📁 [01_resilient_api_ingest](./level-04-month1-production-pipeline/01_resilient_api_ingest)
  * **설명:** 지수 백오프 재시도 로직과 Pydantic 스키마 검증이 내장된 컨테이너 기반 API 수집기 실습입니다.
  * **실행:** `bash ./level-04-month1-production-pipeline/01_resilient_api_ingest/run.sh`
* 📁 [02_db_idempotent_upsert](./level-04-month1-production-pipeline/02_db_idempotent_upsert)
  * **설명:** 자산 시세 데이터의 멱등적 적재와 파이프라인 감사 로그 기록을 컨테이너에서 1차/2차 연속 실행하여 정합성을 검증합니다.
  * **실행:** `bash ./level-04-month1-production-pipeline/02_db_idempotent_upsert/run.sh`
* 📁 [03_full_month1_pipeline](./level-04-month1-production-pipeline/03_full_month1_pipeline)
  * **설명:** **[Month 1 종합 미션 과제]** Multi-stage 빌드, PostgreSQL DW, 모듈화된 Python ETL(`collector`/`transformer`/`loader`), 원클릭 E2E 검증 스크립트가 모두 포함된 완전체 프로젝트입니다.
  * **실행:** `bash ./level-04-month1-production-pipeline/03_full_month1_pipeline/run_e2e_pipeline.sh`

---

## 🛠️ 실습 과제

> ✅ **자동 채점 & 정답:** 과제를 풀고 [`exercises/check.py`](./exercises/README.md)로 채점하세요. 정답과 해설은 [`exercises/solutions/`](./exercises/solutions/ANSWERS.md)에 있습니다.

1. **[Level 1 과제]**  
   [03_volume_persistence.sh](./level-01-docker-basics/03_volume_persistence.sh)를 참고하여, 호스트의 `./logs` 디렉토리를 컨테이너의 `/app/logs`에 바인드 마운트하여 컨테이너에서 생성된 로그가 로컬 호스트 머신에 실시간으로 기록되는지 확인하세요.
2. **[Level 2 과제]**  
   [01_multistage_build](./level-02-dockerfile-optimization/01_multistage_build)의 Dockerfile에서 `Stage 1`의 패키지 설치 경로를 변경하고, 최종 이미지가 `Stage 1`을 단일 단계로 빌드했을 때 대비 용량이 얼마나 줄어들었는지 `docker images` 명령어로 비교하세요.
3. **[Level 3 과제]**  
   [02_etl_db_pipeline](./level-03-compose-orchestration/02_etl_db_pipeline)의 `docker-compose.yml`에서 PostgreSQL의 `healthcheck` 간격을 의도적으로 늘려보고, ETL 컨테이너가 정확히 DB 준비 완료 시점까지 대기한 후 실행되는지 로그 순서를 분석하세요.
4. **[Level 4 종합 과제]**  
   [03_full_month1_pipeline](./level-04-month1-production-pipeline/03_full_month1_pipeline)의 `run_e2e_pipeline.sh`를 실행하여 전체 파이프라인의 수집 ➔ 정제 ➔ 멱등 적재 ➔ SQL 검증 과정을 완료하고, `mart_asset_daily_prices` 및 `pipeline_execution_audit` 테이블의 쿼리 결과 화면을 캡처하세요.

---

## 🎯 기술 면접 & 실무 Q&A

* **Q: Docker Multi-Stage Build를 데이터 엔지니어링 파이프라인에 반드시 도입해야 하는 이유는 무엇인가요?**
  * **A:** Python 기반 데이터 처리 라이브러리(`psycopg2`, `pandas`, `numpy`, `pyarrow` 등)는 C 기반 확장을 포함하고 있어 설치 시 `gcc`, `g++`, `libpq-dev`, `python3-dev` 등의 무거운 컴파일러와 헤더 패키지가 필요합니다. 이를 단일 단계 이미지에 그대로 두면 이미지 크기가 1GB를 초과하고 불필요한 빌드 도구로 인한 보안 취약점이 남게 됩니다. Multi-stage 빌드를 사용하면 빌더 단계에서만 컴파일을 수행하고 최종 런타임에는 빌드된 휠(`/root/.local`)만 복사함으로써 **이미지 용량을 80~90% 이상 절감**하고 **보안 공격 표면을 최소화**할 수 있습니다.
* **Q: Docker Compose에서 `depends_on`만으로 데이터베이스 연동 컨테이너를 기동할 때 발생하는 문제와 올바른 해결책은?**
  * **A:** 기본 `depends_on`은 대상 컨테이너의 프로세스가 시작(Started)되었는지만 확인할 뿐, PostgreSQL 데몬이 내부 초기화를 마치고 포트(5432) 수신을 완료했는지는 알 수 없습니다. 이로 인해 ETL 컨테이너가 즉시 DB 접속을 시도하다 `Connection Refused` 에러로 실패하게 됩니다. 올바른 해결책은 DB 서비스에 `healthcheck`(`pg_isready`)를 정의하고, 의존 컨테이너에서 `depends_on: { dw_postgres: { condition: service_healthy } }` 옵션을 명시하여 완벽히 준비될 때까지 안전하게 대기하도록 구성하는 것입니다.
* **Q: 데이터 파이프라인에서 '멱등성(Idempotency)'이란 무엇이며, 데이터베이스 적재 시 어떻게 구현하나요?**
  * **A:** 멱등성이란 동일한 파이프라인이나 작업을 여러 번 실행하더라도 시스템의 최종 상태와 데이터 결과가 한 번 실행했을 때와 동일하게 유지되는 성질을 의미합니다. 네트워크 오류나 컨테이너 비정상 종료로 인한 재실행 시 데이터가 중복 적재되는 것을 막기 위해, 데이터베이스의 유니크 키(예: `symbol` + `batch_date`)를 설정하고 `INSERT ... ON CONFLICT (...) DO UPDATE SET ...` (UPSERT) 구문을 사용하거나 스테이징 테이블 교체 전략을 적용하여 멱등성을 보장합니다.
