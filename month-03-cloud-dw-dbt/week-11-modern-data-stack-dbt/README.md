# 📂 Week 11: 모던 데이터 스택과 dbt 데이터 변환 (Data Build Tool)

> **💡 학습 가이드**  
> 모던 데이터 스택(Modern Data Stack)의 핵심 변환 엔진인 **dbt (data build tool)**의 디렉터리 아키텍처, 계보(Lineage) 관리, Jinja 매크로, 데이터 품질 테스트 및 증분 모델(Incremental Strategy)을 마스터합니다.  
> 본 가이드는 **프로젝트 구조 & Staging 모델(Level 1)**부터 **Intermediate/Marts 모델 & 매크로(Level 2)**, **Generic/Singular 데이터 품질 테스트(Level 3)**, **Incremental Merge 전략 & 자동화 오케스트레이터(Level 4)**까지 단계별로 체계화되어 있습니다.  
> **모든 레벨은 실제 `dbt` CLI로 동작합니다.** 러너 스크립트는 SQL을 재구현하지 않고 `dbt seed / run / test / docs generate`를 그대로 호출하므로, `models/` 아래 SQL을 수정하면 러너 출력이 실제로 바뀝니다.

---

## ⚙️ 환경 설정 (dbt + DuckDB)

로컬 파일 기반 **DuckDB** 어댑터를 사용하므로 **Docker나 클라우드 계정이 필요 없습니다.** (`week11.duckdb` 파일 1개로 동작)

```bash
# 1. dbt-core + dbt-duckdb 설치
pip install -r requirements.txt

# 2. 시드 데이터 로드 (seeds/raw_orders.csv, seeds/raw_events.csv → DuckDB)
dbt seed --profiles-dir .

# 3. 모델 빌드 (staging → intermediate → marts)
dbt run --profiles-dir .

# 4. 데이터 품질 테스트
dbt test --profiles-dir .

# 5. 데이터 카탈로그 & Lineage 문서 생성
dbt docs generate --profiles-dir .
```

> 각 레벨의 Python 러너(`python level-01-dbt-basics/run_dbt_demo.py` 등)는 내부적으로 위 `dbt` 명령을 `subprocess`로 실행하고 DuckDB 결과를 조회해 보여줍니다. `models/staging/stg_orders.sql`을 편집한 뒤 러너를 다시 실행하면 변경이 그대로 반영됩니다.

---

## 🗺️ 학습 로드맵 & 실습 구성

```
[Level 1: dbt 프로젝트 구조 & Staging (dbt Basics)]
  ├─ dbt_project.yml                 👉 dbt 전역 설정 및 Materialization 기본값 정의
  ├─ models/staging/stg_orders.sql   👉 원천 데이터 클렌징 및 Staging View 모델
  └─ level-01-dbt-basics/run_dbt_demo.py 👉 Level 1 실행 검증 러너

[Level 2: Core 모델링 & 매크로 (Marts & Macros)]
  ├─ models/intermediate/int_user_orders.sql 👉 사용자 단위 집계 Intermediate View
  ├─ models/marts/fct_daily_sales.sql 👉 비즈니스 마트 Table 모델
  ├─ macros/generate_date_range.sql  👉 Jinja 기반 동적 날짜 생성 재사용 매크로
  └─ level-02-dbt-core/run.py        👉 Level 2 모델링 파이프라인 러너

[Level 3: 데이터 품질 테스트 (dbt Tests)]
  ├─ models/staging/schema.yml       👉 Generic Tests (unique, not_null, accepted_values)
  ├─ tests/assert_total_amount_positive.sql 👉 Singular Test (음수 금액 검출 쿼리)
  └─ level-03-dbt-tests/test_runner.py 👉 dbt test 검증 러너

[Level 4: 프로덕션 증분 모델 & 문서화 (Incremental & Production)]
  ├─ models/marts/fct_events_incremental.sql 👉 is_incremental() 매크로 & Merge 전략
  └─ level-04-dbt-production/dbt_orchestrator.py 👉 seed ➔ run ➔ test ➔ docs 자동화 오케스트레이터
```

---

## 🟢 Level 1: dbt 프로젝트 구조 & Staging
* 📄 [dbt_project.yml](./dbt_project.yml)
* 📄 [stg_orders.sql](./models/staging/stg_orders.sql)
* 🚀 **실행 러너:** `python level-01-dbt-basics/run_dbt_demo.py`

---

## 🟡 Level 2: Core 모델링 & 매크로
* 📄 [int_user_orders.sql](./models/intermediate/int_user_orders.sql)
* 📄 [fct_daily_sales.sql](./models/marts/fct_daily_sales.sql)
* 📄 [generate_date_range.sql](./macros/generate_date_range.sql)
* 🚀 **실행 러너:** `python level-02-dbt-core/run.py`

---

## 🟠 Level 3: 데이터 품질 테스트
* 📄 [schema.yml](./models/staging/schema.yml)
* 📄 [assert_total_amount_positive.sql](./tests/assert_total_amount_positive.sql)
* 🚀 **실행 러너:** `python level-03-dbt-tests/test_runner.py`

---

## 🔴 Level 4: 프로덕션 증분 모델 & 문서화
* 📄 [fct_events_incremental.sql](./models/marts/fct_events_incremental.sql)
* 📄 [dbt_orchestrator.py](./level-04-dbt-production/dbt_orchestrator.py)
* 🚀 **통합 실행:** `python level-04-dbt-production/dbt_orchestrator.py`

---

## 🛠️ 실습 과제

1. **[Level 1 과제]** [stg_orders.sql](./models/staging/stg_orders.sql)에 주문 상태별 한국어 라벨 컬럼(`status_kr`)을 생성하는 CASE WHEN 문을 추가하세요.
2. **[Level 2 과제]** [fct_daily_sales.sql](./models/marts/fct_daily_sales.sql)에 결제 유저 수(`COUNT(DISTINCT user_id) AS paying_users`) 컬럼을 추가하세요.
3. **[Level 3 과제]** [schema.yml](./models/staging/schema.yml)에 외래키 참조 무결성 검증 테스트(`relationships: to=ref('dim_users'), field=user_id`)를 추가하세요.
4. **[Level 4 과제]** [fct_events_incremental.sql](./models/marts/fct_events_incremental.sql)에서 멱등성을 유지하면서 과거 3일 치의 지연 도착 데이터를 포함하여 병합(Merge)하는 Lookback Window 필터 조건을 작성하세요.

---

## 🎯 기술 면접 & 실무 Q&A

* **Q: dbt에서 Staging, Intermediate, Marts 레이어를 분리하는 이유는 무엇인가요?**
  * **A:** **Staging (stg_)**은 원천 테이블의 1:1 클렌징(컬럼명 표준화, 타입 캐스팅, 기본 필터링)을 담당하여 원천 변경에 따른 영향도를 격리합니다. **Intermediate (int_)**는 복잡한 다중 조인 및 비즈니스 전처리 단계를 모듈화하여 코드 중복을 제거합니다. **Marts (fct_/dim_)**는 최종 분석가/BI 툴이 즉시 소비할 수 있는 스타 스키마 형태의 고성능 집계 테이블을 제공합니다. 이 3계층 분리를 통해 **데이터 계보(Lineage)의 투명성과 재사용성, 유지보수성**이 극대화됩니다.
