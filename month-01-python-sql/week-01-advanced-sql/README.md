# 📂 Week 01: 단계별로 정복하는 고급 SQL & 쿼리 최적화 (Advanced SQL)

> SQL이 처음이라면 먼저 [SQL 기초 선수 과정(Level 0)](./level-00-sql-basics/README.md)을 완료하세요. `SELECT`, `WHERE`, `GROUP BY`, `JOIN`의 기초를 익힌 뒤 아래 Level 1부터 진행하면 됩니다.

> **💡 학습 가이드 / Course Overview**  
> 본 부트캠프의 SQL 실습 환경은 엔터프라이즈 데이터 엔지니어링 표준인 **PostgreSQL 12+**를 기준으로 작성되었습니다.  
> 데이터 엔지니어링 실무에서 SQL은 단순 데이터 조회를 넘어 **대용량 데이터 변환(ELT/dbt), 이벤트 세션화, 멱등적 데이터 마트 구축, 쿼리 성능 튜닝**의 핵심 언어입니다.  
> 본 가이드는 **CTE & 윈도우 함수(Level 1)**부터 **이벤트 세션화 및 코호트 리텐션(Level 2)**, **멱등적 UPSERT & SCD Type 2(Level 3)**, **인덱스 내부 원리 & 실행 계획(EXPLAIN) 튜닝(Level 4)**까지 난이도별 4단계로 구성되어 있습니다.  
> **모든 레벨에는 실습용 PostgreSQL 더미 데이터 생성 SQL(`00_seed_dummy_data.sql`), 12개의 독립 SQL 및 자동 실행 Python 러너(`run.py`)가 제공됩니다.**

---

## 🗄️ 실습용 더미 데이터 (Seed Data) 안내
DBeaver, DataGrip, VS Code SQL Tools, `psql` 등의 데이터베이스 클라이언트에서 실습할 수 있도록 **PostgreSQL 표준 DDL/DML 더미 데이터 스크립트**를 제공합니다.

* 🌟 **[전체 실습 한번에 셋업]** [00_init_all_week1_dummy_data.sql](./00_init_all_week1_dummy_data.sql) (Week 01의 Level 1~4 모든 테이블과 5만 건 데이터를 한 번에 생성)
* ⚪ **[Level 0 전용 셋업]** [level-00-sql-basics/00_seed_dummy_data.sql](./level-00-sql-basics/00_seed_dummy_data.sql) (SQL 기초용 `shop_customers`, `shop_products`, `shop_orders`)
* 🟢 **[Level 1 전용 셋업]** [level-01-basic-analysis/00_seed_dummy_data.sql](./level-01-basic-analysis/00_seed_dummy_data.sql)
* 🟡 **[Level 2 전용 셋업]** [level-02-business-patterns/00_seed_dummy_data.sql](./level-02-business-patterns/00_seed_dummy_data.sql)
* 🟠 **[Level 3 전용 셋업]** [level-03-pipeline-idempotency/00_seed_dummy_data.sql](./level-03-pipeline-idempotency/00_seed_dummy_data.sql)
* 🔴 **[Level 4 전용 셋업]** [level-04-tuning-explain/00_seed_dummy_data.sql](./level-04-tuning-explain/00_seed_dummy_data.sql) (`generate_series` 활용 50,000건 생성)

---

## 🐘 주요 DBMS별 SQL 문법 핵심 차이 비교

데이터 엔지니어링 환경(PostgreSQL, BigQuery/Snowflake, MySQL, SQLite)에 따른 주요 함수 비교입니다:

| 기능 / 연산 | **PostgreSQL (부트캠프 표준)** | **Snowflake / BigQuery** | **MySQL 8.0+** | **SQLite** (로컬 경량) |
| :--- | :--- | :--- | :--- | :--- |
| **월 단위 날짜 포맷** | `TO_CHAR(dt, 'YYYY-MM')` | `TO_VARCHAR(dt, 'YYYY-MM')` | `DATE_FORMAT(dt, '%Y-%m')` | `strftime('%Y-%m', dt)` |
| **시간 차이 (초/분)** | `EXTRACT(EPOCH FROM (t2 - t1))` | `DATEDIFF('second', t1, t2)` | `TIMESTAMPDIFF(SECOND, t1, t2)` | `unixepoch(t2) - unixepoch(t1)` |
| **다차원 소계/총계** | `GROUP BY ROLLUP (col1, col2)` | `GROUP BY ROLLUP (col1, col2)` | `GROUP BY col1, col2 WITH ROLLUP` | `UNION ALL` 서브쿼리 에뮬레이션 |
| **멱등적 UPSERT** | `ON CONFLICT (pk) DO UPDATE` | `MERGE INTO target USING ...` | `ON DUPLICATE KEY UPDATE` | `ON CONFLICT (pk) DO UPDATE` |
| **실행 계획 분석** | `EXPLAIN (ANALYZE, BUFFERS)` | `EXPLAIN USING TEXT` | `EXPLAIN ANALYZE` / `FORMAT=TREE` | `EXPLAIN QUERY PLAN` |
| **대용량 수열 생성** | `generate_series(1, N)` | `TABLE(GENERATOR(ROWCOUNT => N))` | `WITH RECURSIVE cte AS (...)` | `WITH RECURSIVE cte AS (...)` |

---

## 🗺️ 학습 로드맵 & 실습 쿼리 구성

```
[Level 0: SQL 기초 선수 과정]
  ├─ 00_seed_dummy_data.sql          👉 고객(shop_customers), 상품(shop_products), 주문(shop_orders) 더미 데이터
  ├─ 01_select_where.sql             👉 SELECT, WHERE, ORDER BY, LIMIT
  ├─ 02_aggregate_group_by.sql       👉 Aggregate Functions, GROUP BY, HAVING
  ├─ 03_join_basics.sql              👉 INNER JOIN & LEFT JOIN (Anti Join)
  └─ 04_join_group_by_report.sql     👉 JOIN + GROUP BY Mini Sales Report

[Level 1: 분석 SQL 업그레이드 & 구조화]
  ├─ 00_seed_dummy_data.sql          👉 유저(users), 주문(orders), 상품(products) 더미 데이터
  ├─ 01_cte_modularization.sql       👉 Multi-Step Data Aggregation and Modularization using CTE
  ├─ 02_window_ranking_dedup.sql     👉 Window Ranking Functions & Deterministic Deduplication
  └─ 03_lead_lag_running_total.sql   👉 Period-over-Period Delta (LEAD/LAG) & Cumulative Running Total

[Level 2: 실무 비즈니스 로직 패턴]
  ├─ 00_seed_dummy_data.sql          👉 웹 로그(events), 로그인(logins), 지역매출 더미 데이터
  ├─ 01_sessionization_gaps.sql      👉 Event Sessionization with 30-Minute Inactivity Threshold
  ├─ 02_retention_cohort.sql         👉 Monthly Acquisition Cohort & Multi-Month Retention Matrix
  └─ 03_multidim_rollup_cube.sql     👉 Multi-Dimensional Aggregations (GROUP BY ROLLUP & GROUPING)

[Level 3: 데이터 파이프라인 & 멱등성]
  ├─ 00_seed_dummy_data.sql          👉 고객 차원/스테이징, SCD Type 2 및 일별 마트 더미 데이터
  ├─ 01_merge_upsert_logic.sql       👉 Idempotent Data Ingestion (UPSERT via ON CONFLICT)
  ├─ 02_scd_type2_dimension.sql      👉 Slowly Changing Dimension Type 2 (SCD Type 2) History Tracking
  └─ 03_staging_atomic_swap.sql      👉 Pre-Ingestion Data Quality Audit & Atomic Partition Swap

[Level 4: 성능 튜닝 & 실행 계획 심화 (도전 과제)]
  ├─ 00_seed_dummy_data.sql          👉 generate_series 활용 50,000건 대용량 테이블 생성
  ├─ 01_explain_query_plan.sql       👉 Query Execution Plan (EXPLAIN ANALYZE) & Index Scan vs Seq Scan
  ├─ 02_composite_index_optimization.sql 👉 Composite Index Column Order & Covering Index (Index Only Scan)
  └─ 03_anti_pattern_refactoring.sql 👉 SQL Anti-Pattern Refactoring & Short-Circuit Evaluation
```

---

## ⚪ Level 0: SQL 기초 선수 과정 (SQL Basics)

Level 1의 사전 지식인 `SELECT`, `WHERE`, `GROUP BY`, `HAVING`, `JOIN`을 작은 이커머스 데이터로 익힙니다. 러너가 각 쿼리 결과를 기대값과 비교하므로 쿼리를 고쳐 보며 스스로 확인할 수 있습니다.

* 📘 **상세 가이드:** [level-00-sql-basics/README.md](./level-00-sql-basics/README.md)
* 📄 **실습 파일:** [01_select_where.sql](./level-00-sql-basics/01_select_where.sql), [02_aggregate_group_by.sql](./level-00-sql-basics/02_aggregate_group_by.sql), [03_join_basics.sql](./level-00-sql-basics/03_join_basics.sql), [04_join_group_by_report.sql](./level-00-sql-basics/04_join_group_by_report.sql)
* 🚀 **실행 러너:** `python3 level-00-sql-basics/run.py`

---

## 🟢 Level 1: 분석 SQL 업그레이드 & 구조화 (Data Aggregation & Window Functions)

기존의 복잡한 중첩 서브쿼리를 탈피하고, 실무에서 가장 많이 쓰이는 **CTE**와 **윈도우 함수**의 핵심을 익힙니다.

### 📚 핵심 개념
1. **CTE (Common Table Expression):** Break complex nested subqueries into readable modular pipeline stages.
2. **Window Ranking Functions:** Compute unique ranking (`ROW_NUMBER()`), tie-skipping (`RANK()`), and dense ranking (`DENSE_RANK()`) within `PARTITION BY` groups.
3. **Period-over-Period & Running Totals:** Leverage `LAG()` and `SUM(...) OVER (...)` for time-series trend analysis.

### 🛠️ 실습 파일 목록 & 상세 문제 지문 (Problem Statements)

#### 💾 [00_seed_dummy_data.sql](./level-01-basic-analysis/00_seed_dummy_data.sql)
* **요약 / Summary:** 실습용 `users`, `orders`, `products` 테이블 생성 및 기초 데이터 적재
* **대상 테이블:** `users` (사용자 마스터), `orders` (주문 내역), `products` (상품 카테고리 및 매출)

#### 📄 [01_cte_modularization.sql](./level-01-basic-analysis/01_cte_modularization.sql)
* **🎯 목표:** CTE 기반 다단계 집계 및 쿼리 모듈화 (Multi-Step Aggregation via CTE)
* **📋 한국어 문제 지문 (서술형 실무 시나리오):**
  > 당신은 이커머스 플랫폼의 데이터 엔지니어입니다. 마케팅 및 CRM 부서에서 매월 높은 금액을 결제하는 우수 고객을 분석하기 위해 월별 고객 주문 요약 데이터를 요청했습니다.  
  > 주문 이력 테이블(`orders`)을 기반으로 각 사용자(`user_id`)의 월별(`ordered_at` 기준 'YYYY-MM') 총 주문 건수(`total_orders`), 총 주문 금액(`total_amount`), 평균 주문 금액(`avg_amount`, 소수점 둘째 자리 반올림)을 집계하세요.  
  > 이 중 해당 월의 총 주문 금액이 100,000원 이상인 고액 구매 고객만을 선별한 뒤, 사용자 마스터 테이블(`users`)과 조인하여 `order_month`, `user_id`, `user_name`, `membership_tier`, `total_orders`, `total_amount`, `avg_amount` 컬럼을 출력하는 SQL 쿼리를 CTE(Common Table Expression)를 활용한 모듈식 파이프라인 구조로 작성하세요.  
  > 최종 결과는 최신 월(`order_month DESC`), 총 주문 금액이 높은 순(`total_amount DESC`)으로 정렬되어야 합니다.
* **📋 English Problem Statement:**
  > You are a data engineer at an e-commerce platform. The CRM team requests a monthly summary of high-spending customers.  
  > Using the `orders` table, compute each user's monthly order statistics (`total_orders`, `total_amount`, and `avg_amount` rounded to 2 decimals). Filter for high-spending users whose monthly spend reaches or exceeds 100,000 KRW, then join with the `users` table to display `order_month`, `user_id`, `user_name`, `membership_tier`, `total_orders`, `total_amount`, and `avg_amount`.  
  > Construct the query using CTE modularization and sort the final result by `order_month DESC, total_amount DESC`.
* 🚀 **실행 러너:** `python3 level-01-basic-analysis/run.py`

#### 📄 [02_window_ranking_dedup.sql](./level-01-basic-analysis/02_window_ranking_dedup.sql)
* **🎯 목표:** 윈도우 순위 함수(`ROW_NUMBER`, `RANK`, `DENSE_RANK`) 비교 및 유저별 최신 주문 추출 (Deterministic Deduplication)
* **📋 한국어 문제 지문 (서술형 실무 시나리오):**
  > 상품 카테고리별 매출 분석 및 데이터 수집 파이프라인의 중복 제거를 위해 다음 두 가지 비즈니스 요구사항을 해결하는 쿼리를 작성하세요:  
  > 1. 상품 테이블(`products`)에서 각 카테고리(`category`) 내 개별 상품(`product_name`)들의 매출액(`sales_amount`) 순위를 비교 분석하고자 합니다. 동일 카테고리 내에서 매출액이 높은 순으로 `ROW_NUMBER() AS row_num`, `RANK() AS rnk`, `DENSE_RANK() AS dense_rnk`를 각각 계산하여 `category, product_name, sales_amount, row_num, rnk, dense_rnk`를 출력하고 `category ASC, sales_amount DESC` 순으로 정렬하여 동점자 처리 방식의 차이를 확인하세요.  
  > 2. 데이터 수집 파이프라인에서 동일 유저의 주문 이벤트가 누적 적재될 때 최신 상태만을 추출해야 합니다. 주문 테이블(`orders`)에서 각 사용자(`user_id`)별로 주문 일시(`ordered_at`)가 가장 최신인 주문 1건만을 `ROW_NUMBER() = 1` 윈도우 함수를 사용하여 추출하고, `order_id, user_id, amount, ordered_at`을 `user_id ASC` 순으로 출력하세요.
* **📋 English Problem Statement:**
  > Solve two ranking and deduplication tasks:  
  > 1. In `products`, rank individual products within each `category` partition by `sales_amount DESC` using `ROW_NUMBER()`, `RANK()`, and `DENSE_RANK()` to compare tie handling. Output `category, product_name, sales_amount, row_num, rnk, dense_rnk` sorted by `category ASC, sales_amount DESC`.  
  > 2. In `orders`, extract exactly one latest order record per `user_id` ordered by `ordered_at DESC` using `ROW_NUMBER() = 1` to perform deterministic deduplication. Output `order_id, user_id, amount, ordered_at` sorted by `user_id ASC`.
* 🚀 **실행 러너:** `python3 level-01-basic-analysis/run.py`

#### 📄 [03_lead_lag_running_total.sql](./level-01-basic-analysis/03_lead_lag_running_total.sql)
* **🎯 목표:** 기간 대비 증감 분석(LEAD/LAG) & 누적 합계(Running Total)
* **📋 한국어 문제 지문 (서술형 실무 시나리오):**
  > 재무 및 매출 분석 팀에서 일별 매출 추이와 누적 성장세를 한눈에 파악할 수 있는 시계열 매출 리포트를 요청했습니다.  
  > 주문 테이블(`orders`)의 데이터를 바탕으로 일자(`order_date`, 'YYYY-MM-DD')별 총 매출액(`daily_amount`)을 집계하세요.  
  > 그리고 윈도우 함수 `LAG()`를 활용하여 직전 영업일의 매출액(`prev_day_amount`, 직전 일자 데이터가 없으면 0)을 구한 뒤, 전일 대비 매출 증감액(`diff_from_prev` = 당일 매출 - 전일 매출)을 계산하세요.  
  > 또한 첫 영업일부터 당일까지의 누적 매출액(`running_total_amount`)을 `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW` 프레임으로 산출하여, `order_date, daily_amount, prev_day_amount, diff_from_prev, running_total_amount` 컬럼을 일자 오름차순(`order_date ASC`)으로 정렬하여 출력하세요.
* **📋 English Problem Statement:**
  > The finance team requests a daily sales growth and cumulative revenue report.  
  > Using `orders`, aggregate total sales (`daily_amount`) by `order_date` ('YYYY-MM-DD'). Use `LAG()` to fetch the previous active day's revenue (`prev_day_amount`, default 0), compute Day-over-Day delta (`diff_from_prev`), and calculate cumulative running total (`running_total_amount`) up to each day. Output all metrics sorted chronologically by `order_date ASC`.
* 🚀 **실행 러너:** `python3 level-01-basic-analysis/run.py`

---

## 🟡 Level 2: 실무 비즈니스 로직 패턴 (Business Logic Patterns)

이커머스/로그 분석 실무에서 자주 요구되는 고급 분석 쿼리를 다룹니다.

### 📚 핵심 개념
1. **Event Sessionization:** Group clickstream events into sessions using 30-minute inactivity thresholds with `LAG()` and cumulative conditional summing.
2. **Cohort Retention:** Measure user stickiness across subsequent months (M0, M1, M2...) based on initial acquisition date.
3. **Multi-Dimensional Rollup:** Generate detailed aggregates, regional subtotals, and grand totals in a single query using `GROUP BY ROLLUP`.

### 🛠️ 실습 파일 목록 & 상세 문제 지문 (Problem Statements)

#### 💾 [00_seed_dummy_data.sql](./level-02-business-patterns/00_seed_dummy_data.sql)
* **요약 / Summary:** 웹 클릭 로그(`user_web_events`), 일별 로그인(`user_daily_logins`), 지역별 매출(`regional_sales`) 더미 데이터 생성

#### 📄 [01_sessionization_gaps.sql](./level-02-business-patterns/01_sessionization_gaps.sql)
* **🎯 목표:** 30분 비활성 임계값 기반 이벤트 세션화 (Event Sessionization with 30-Minute Inactivity Threshold)
* **📋 한국어 문제 지문 (서술형 실무 시나리오):**
  > 웹 로그 분석 시스템을 구축하기 위해 유저의 연속된 클릭스트림 이벤트 로그(`user_web_events`)를 개별 탐색 세션(Session) 단위로 분할하여 지표를 집계해야 합니다.  
  > 동일 유저의 연속된 두 이벤트 사이의 시간 간격이 30분(1800초) 이상 벌어지거나 유저의 첫 번째 이벤트인 경우 새로운 세션의 시작(`is_new_session = 1`)으로 간주합니다.  
  > 윈도우 함수 `LAG`와 누적 합계를 활용하여 각 유저별로 고유한 세션 식별자(`session_id`: `user_id || '_S' || 세션번호`)를 부여하고, 각 세션별로 `session_id`, `user_id`, 세션 내 발생한 총 이벤트 건수(`event_count`), 세션 시작 시각(`session_start_time`), 세션 종료 시각(`session_end_time`), 총 세션 체류 시간(`session_duration_seconds`, 초 단위 반올림)을 집계하여 `session_start_time ASC` 순으로 출력하세요.
* **📋 English Problem Statement:**
  > You are designing a clickstream event sessionization engine from `user_web_events`.  
  > Define a new session whenever the inactivity gap between consecutive events for the same user reaches or exceeds 30 minutes (1800 seconds), or for the user's very first event. Assign a deterministic `session_id` using a running cumulative sum of session start flags (`user_id || '_S' || cumulative_sum`).  
  > Aggregate and output `session_id, user_id, event_count, session_start_time, session_end_time, session_duration_seconds` sorted chronologically by `session_start_time ASC`.
* 🚀 **실행 러너:** `python3 level-02-business-patterns/run.py`

#### 📄 [02_retention_cohort.sql](./level-02-business-patterns/02_retention_cohort.sql)
* **🎯 목표:** 월별 유입 코호트 & 다중 월 리텐션 매트릭스 (Monthly Acquisition Cohort & Multi-Month Retention Matrix)
* **📋 한국어 문제 지문 (서술형 실무 시나리오):**
  > 서비스 성장 지표를 측정하기 위해 신규 유입 고객의 월별 코호트 리텐션(Cohort Retention Matrix)을 산출하고자 합니다.  
  > 일별 로그인 이력 테이블(`user_daily_logins`)을 기반으로 각 유저의 최초 로그인 일자가 속한 월을 유입 코호트 월(`cohort_month`, 'YYYY-MM')로 정의하세요.  
  > 이후 각 유저의 로그인 활동이 최초 유입 월로부터 몇 개월 후(`month_index`: M0=0, M1=1, M2=2...)에 발생했는지를 계산한 뒤, 코호트별 최초 유입 유저 수(`m0_initial_users`), M0/M1/M2 월별 고유 활성 유저 수(`m0_active`, `m1_active`, `m2_active`), 그리고 최초 유입 유저 대비 잔존율(`m1_retention_rate %`, `m2_retention_rate %`, 소수점 첫째 자리 반올림)을 피벗 형태로 집계하여 `cohort_month ASC` 순으로 정렬하여 출력하세요.
* **📋 English Problem Statement:**
  > Measure user retention using `user_daily_logins` across acquisition cohorts.  
  > Determine each user's earliest login month as their `cohort_month` ('YYYY-MM'), compute the month index offset (`month_index`: 0 for M0, 1 for M1, 2 for M2...), and aggregate baseline cohort user count (`m0_initial_users`). Derive active user counts and retention percentage rates for M0, M1, and M2, then output the pivoted cohort matrix sorted by `cohort_month ASC`.
* 🚀 **실행 러너:** `python3 level-02-business-patterns/run.py`

#### 📄 [03_multidim_rollup_cube.sql](./level-02-business-patterns/03_multidim_rollup_cube.sql)
* **🎯 목표:** 다차원 계층 집계 (Multi-Dimensional Aggregations via GROUP BY ROLLUP & GROUPING)
* **📋 한국어 문제 지문 (서술형 실무 시나리오):**
  > 경영진 보고용 매출 리포트를 생성하기 위해 지역별/카테고리별 상세 매출부터 지역 소계, 전사 총계까지 한 번에 확인할 수 있는 다차원 계층 집계 쿼리를 작성해야 합니다.  
  > 지역 매출 테이블(`regional_sales`)을 기반으로 `UNION ALL` 연산자 없이 PostgreSQL의 `GROUP BY ROLLUP (region, category)`과 `GROUPING()` 함수만을 활용하여, 지역 및 카테고리별 상세 매출('DETAIL'), 지역별 전체 카테고리 소계('SUBTOTAL', 카테고리명 '--- ALL CATEGORIES ---'), 전사 전체 총계('TOTAL', 지역명 '=== ALL REGIONS ===', 카테고리명 '=== GRAND TOTAL ===')를 단일 쿼리로 산출하세요.  
  > 결과는 `region, category, total_sales, agg_level` 컬럼으로 구성하고 상세 내역, 지역별 소계, 전사 총계 순서로 깔끔하게 정렬하여 출력하세요.
* **📋 English Problem Statement:**
  > Generate a unified executive sales hierarchy report from `regional_sales` without using `UNION ALL`.  
  > Use `GROUP BY ROLLUP (region, category)` and the `GROUPING()` function to dynamically identify and label detailed sales ('DETAIL'), regional subtotals across categories ('SUBTOTAL', category '--- ALL CATEGORIES ---'), and the company-wide grand total ('TOTAL', region '=== ALL REGIONS ===', category '=== GRAND TOTAL ==='). Output `region, category, total_sales, agg_level` sorted hierarchically.
* 🚀 **실행 러너:** `python3 level-02-business-patterns/run.py`

---

## 🟠 Level 3: 데이터 파이프라인 & 멱등성 (Data Pipeline & Idempotency)

데이터 엔지니어링 파이프라인의 핵심인 재실행 안전성(Idempotency)과 데이터 이력 관리 기법을 익힙니다.

### 📚 핵심 개념
1. **Idempotent UPSERT (`ON CONFLICT DO UPDATE`):** Safe re-execution of batch ingestion without duplicate rows or primary key collision errors.
2. **SCD Type 2 History Tracking:** Preserve full historical state changes by expiring previous records (`end_date`, `is_current = 0`) and inserting new active versions (`is_current = 1`).
3. **Atomic Partition Swap:** Verify staging data quality and atomically swap the target mart partition within a transaction.

### 🛠️ 실습 파일 목록 & 상세 문제 지문 (Problem Statements)

#### 💾 [00_seed_dummy_data.sql](./level-03-pipeline-idempotency/00_seed_dummy_data.sql)
* **요약 / Summary:** 고객 차원/스테이징(`dim_customers`, `staging_customers`), SCD Type 2(`dim_user_scd2`, `staging_user_updates`), 일별 마트(`mart_daily_sales`, `staging_daily_sales`) 테이블 및 기초 데이터 생성

#### 📄 [01_merge_upsert_logic.sql](./level-03-pipeline-idempotency/01_merge_upsert_logic.sql)
* **🎯 목표:** 멱등적 데이터 적재 (Idempotent Data Ingestion via UPSERT / ON CONFLICT)
* **📋 한국어 문제 지문 (서술형 실무 시나리오):**
  > 일별 배치 수집 파이프라인에서 원천 시스템의 고객 정보 변경분을 타겟 데이터 웨어하우스 차원 테이블(`dim_customers`)에 안전하게 동기화해야 합니다.  
  > 네트워크 장애나 워크플로우 재시도로 인해 파이프라인이 여러 번 중복 실행되더라도 PK 충돌 에러나 데이터 중복이 발생하지 않는 멱등성(Idempotency)을 보장해야 합니다.  
  > 신규 인입 데이터(`staging_customers`)를 `dim_customers`에 적재하되, 이미 존재하는 `customer_id`인 경우 최신 고객명(`customer_name`), 이메일(`email`), 거주 도시(`city`)를 갱신하고 수정 시각(`updated_at`)을 현재 시각으로 갱신하는 PostgreSQL `ON CONFLICT (customer_id) DO UPDATE` UPSERT 쿼리를 작성하고, 적재 결과를 `customer_id ASC` 순으로 조회하여 검증하세요.
* **📋 English Problem Statement:**
  > Synchronize incoming customer batches (`staging_customers`) into target dimension (`dim_customers`) idempotently.  
  > Ensure that repeated batch execution never raises PK conflict errors or creates duplicate rows. Insert incoming records, but when a `customer_id` already exists, update `customer_name, email, city` with new values and set `updated_at = CURRENT_TIMESTAMP`. Query `dim_customers` sorted by `customer_id ASC` to verify data consistency.
* 🚀 **실행 러너:** `python3 level-03-pipeline-idempotency/run.py`

#### 📄 [02_scd_type2_dimension.sql](./level-03-pipeline-idempotency/02_scd_type2_dimension.sql)
* **🎯 목표:** 느리게 변화하는 차원 이력 관리 (Slowly Changing Dimension Type 2 History Tracking)
* **📋 한국어 문제 지문 (서술형 실무 시나리오):**
  > 고객의 멤버십 등급(`tier`)이나 거주지 주소(`address`)가 변경될 때 기존 데이터를 덮어쓰지 않고 과거 이력을 영구 보존하여 과거 특정 시점의 데이터 감사가 가능하도록 SCD Type 2(Slowly Changing Dimension Type 2) 파이프라인을 구축해야 합니다.  
  > 새로운 고객 변경분(`staging_user_updates`)이 인입되었을 때, 기존 활성 차원(`dim_user_scd2`, `is_current = 1`)에서 `tier` 또는 `address`가 변경된 대상 레코드의 유효 종료일시를 변경 일자(`end_date = '2026-08-30 00:00:00'`)로 갱신하고 `is_current = 0`으로 만료 처리하세요.  
  > 이어서 변경된 고객의 새 버전 및 신규 등록 고객을 `is_current = 1`, `start_date = '2026-08-30 00:00:00'`, `end_date = '9999-12-31 23:59:59'`로 신규 삽입한 뒤, 전체 감사 이력을 `user_id ASC, start_date ASC` 순으로 조회하여 이력 추적 상태를 검증하세요.
* **📋 English Problem Statement:**
  > Implement an SCD Type 2 dimension pipeline on `dim_user_scd2` to preserve historical user state changes from `staging_user_updates`.  
  > Expire modified active records (`is_current = 1`) by setting `end_date = '2026-08-30 00:00:00'` and `is_current = 0`. Next, insert new active versions alongside brand new users with `is_current = 1, start_date = '2026-08-30 00:00:00', end_date = '9999-12-31 23:59:59'`. Query full history sorted by `user_id, start_date ASC` to audit version tracks.
* 🚀 **실행 러너:** `python3 level-03-pipeline-idempotency/run.py`

#### 📄 [03_staging_atomic_swap.sql](./level-03-pipeline-idempotency/03_staging_atomic_swap.sql)
* **🎯 목표:** 사전 데이터 품질 검증(DQ Audit) 및 원자적 파티션 교체 (Atomic Partition Swap)
* **📋 한국어 문제 지문 (서술형 실무 시나리오):**
  > 프로덕션 데이터 마트의 신뢰성을 보장하기 위해, 원천 배치 데이터를 마트에 직접 쓰지 않고 데이터 품질(DQ) 감사와 트랜잭션 원자적 파티션 교체(Atomic Partition Swap)를 수행하는 적재 파이프라인을 구현해야 합니다.  
  > 먼저 일별 스테이징 테이블(`staging_daily_sales`)에서 '2026-08-30' 배치 데이터의 총 건수와 매출 총액을 확인하고, 결측치나 0 이하의 비정상 주문 금액(`order_amount IS NULL OR order_amount <= 0`)이 0건인지 사전에 검증하세요.  
  > 품질 검증이 통과되면 프로덕션 마트(`mart_daily_sales`)에서 해당 일자(`batch_date = '2026-08-30'`)의 기존 파티션을 삭제(`DELETE`)한 후, 스테이징 데이터를 매장(`store_id`)별로 집계하여 원자적으로 삽입(`INSERT`)하고 최종 마트 데이터를 `batch_date, store_id ASC` 순으로 조회하여 결과를 확인하세요.
* **📋 English Problem Statement:**
  > Guard production mart integrity using staging audit and atomic partition replacement.  
  > First, audit the incoming '2026-08-30' batch in `staging_daily_sales` to verify record counts, gross sales, and confirm zero invalid rows (`order_amount IS NULL OR <= 0`). Upon validation, execute an idempotent partition swap on `mart_daily_sales` for `batch_date = '2026-08-30'` by deleting the existing slice and inserting validated aggregated records grouped by `store_id`. Verify final mart results sorted by `batch_date, store_id ASC`.
* 🚀 **실행 러너:** `python3 level-03-pipeline-idempotency/run.py`

---

## 🔴 Level 4: 성능 튜닝 & 실행 계획 심화 (Query Tuning & Performance)

대용량 테이블에서 인덱스 내부 구조를 이해하고 쿼리 실행 계획(`EXPLAIN (ANALYZE, BUFFERS)`)을 분석하여 쿼리를 최적화합니다.

### 📚 핵심 개념
1. **Execution Plan Analysis (`EXPLAIN ANALYZE`):** Distinguish `Seq Scan` (Full Table Scan) from `Index Scan / Bitmap Index Scan` and optimize buffer page reads.
2. **Composite & Covering Index (`INCLUDE`):** Order equality filters before range filters in composite indexes, and achieve `Index Only Scan` to eliminate heap lookups.
3. **Anti-Pattern Refactoring:** Transform non-sargable expressions (`TO_CHAR(col) = ...`) into indexed range scans, and replace `COUNT(*) > 0` with `EXISTS` short-circuit evaluation.

### 🛠️ 실습 파일 목록 & 상세 문제 지문 (Problem Statements)

#### 💾 [00_seed_dummy_data.sql](./level-04-tuning-explain/00_seed_dummy_data.sql)
* **요약 / Summary:** PostgreSQL `generate_series` 함수를 활용하여 50,000건의 대용량 주문 테이블(`big_orders`) 초고속 생성

#### 📄 [01_explain_query_plan.sql](./level-04-tuning-explain/01_explain_query_plan.sql)
* **🎯 목표:** 실행 계획 분석(EXPLAIN ANALYZE) 및 B-Tree 인덱스 스캔 튜닝 (Index Scan vs Seq Scan)
* **📋 한국어 문제 지문 (서술형 실무 시나리오):**
  > 50,000건의 주문 데이터가 적재된 대용량 테이블 `big_orders`에서 특정 사용자(`user_id = 'user_999'`)의 주문 내역을 조회하는 쿼리가 서비스 응답 지연을 유발하고 있습니다.  
  > `EXPLAIN (ANALYZE, BUFFERS)` 명령어를 사용하여 인덱스가 없는 상태에서의 실행 계획을 분석하고, 전체 테이블을 풀 스캔하는 `Seq Scan` 방식과 높은 버퍼 블록 I/O 비용을 확인하세요.  
  > 이후 `user_id` 컬럼에 B-Tree 인덱스 `idx_big_orders_user_id`를 생성한 뒤, 동일한 조회 쿼리의 실행 계획을 재분석하여 `Index Scan` 또는 `Bitmap Index Scan`으로의 경로 전환과 실행 시간 및 버퍼 I/O의 획기적인 절감 효과를 검증하세요.
* **📋 English Problem Statement:**
  > An unindexed user query on 50,000-row `big_orders` (`WHERE user_id = 'user_999'`) causes latency.  
  > Run `EXPLAIN (ANALYZE, BUFFERS)` to observe the baseline `Seq Scan` and heavy buffer reads. Next, create a B-Tree index on `user_id` (`idx_big_orders_user_id`), then re-run the plan analysis on the identical query to verify the transition to `Index Scan` and measure dramatic execution time and I/O improvements.
* 🚀 **실행 러너:** `python3 level-04-tuning-explain/run.py`

#### 📄 [02_composite_index_optimization.sql](./level-04-tuning-explain/02_composite_index_optimization.sql)
* **🎯 목표:** 결합 인덱스 선두 컬럼 순서 및 커버링 인덱스(Covering Index / Index Only Scan)
* **📋 한국어 문제 지문 (서술형 실무 시나리오):**
  > 주문 완료 상태와 특정 일자 이후의 주문을 빈번하게 조회하는 다중 조건 검색 쿼리(`WHERE status = 'COMPLETED' AND ordered_at >= '2026-08-15 00:00:00'`)의 성능을 극대화하기 위한 인덱스 설계 전략을 수립해야 합니다.  
  > 인덱스 컬럼 순서 규칙에 따라 등치(`=`) 비교 컬럼을 선두에 배치한 `(status, ordered_at)` 결합 인덱스(`idx_orders_status_date`)를 생성하고 `EXPLAIN (ANALYZE, BUFFERS)`를 통해 인덱스 레인지 스캔 효율성을 분석하세요.  
  > 이어서 조회 대상 컬럼(`amount`)을 인덱스 리프 노드에 부가 데이터로 포함하는 커버링 인덱스(`idx_orders_covering ... INCLUDE (amount)`)를 생성하여, 실제 테이블 본문(Heap Page) 접근을 100% 제거하는 `Index Only Scan`을 유도하고 Heap Fetches I/O가 완전히 제거됨을 입증하세요.
* **📋 English Problem Statement:**
  > Formulate an optimal multi-column index strategy for `WHERE status = 'COMPLETED' AND ordered_at >= '2026-08-15 00:00:00'`.  
  > First, build composite index `(status, ordered_at)` with the equality column first and analyze range scan performance via `EXPLAIN (ANALYZE, BUFFERS)`. Second, construct a covering index `INCLUDE (amount)` so that queries selecting `status, ordered_at, amount` execute as an `Index Only Scan`, eliminating heap lookups completely (Heap Fetches: 0).
* 🚀 **실행 러너:** `python3 level-04-tuning-explain/run.py`

#### 📄 [03_anti_pattern_refactoring.sql](./level-04-tuning-explain/03_anti_pattern_refactoring.sql)
* **🎯 목표:** SQL 대표 안티패턴 리팩토링 및 단락 평가(Short-Circuit Evaluation)
* **📋 한국어 문제 지문 (서술형 실무 시나리오):**
  > 대규모 트래픽이 발생하는 프로덕션 데이터베이스에서 CPU 및 I/O 병목을 유발하는 대표적인 SQL 안티패턴 2가지를 발견하여 쿼리 리팩토링을 진행해야 합니다.  
  > 첫 번째로, 인덱스가 걸린 날짜 컬럼을 함수로 감싸 B-Tree 인덱스 탐색을 무력화시키는 비효율 쿼리(`WHERE TO_CHAR(ordered_at, 'YYYY-MM') = '2026-08'`)를 B-Tree 인덱스 범위 검색이 가능한 S-argable 조건(`WHERE ordered_at >= '2026-08-01 00:00:00' AND ordered_at < '2026-09-01 00:00:00'`)으로 리팩토링하여 풀 테이블 스캔을 방지하세요.  
  > 두 번째로, 특정 고객의 주문 존재 여부만을 확인할 목적으로 매칭되는 전체 행을 끝까지 세는 비효율적인 `COUNT(*) > 0` 쿼리를, 첫 번째 매칭 레코드를 발견하는 즉시 테이블 스캔을 중단하는 `SELECT EXISTS(SELECT 1 FROM ...)` 단락 평가(Short-Circuit Evaluation) 구조로 리팩토링하여 최적화하세요.
* **📋 English Problem Statement:**
  > Refactor two production SQL performance anti-patterns into sargable and short-circuit optimized queries:  
  > 1. Transform non-sargable function-wrapped predicate `WHERE TO_CHAR(ordered_at, 'YYYY-MM') = '2026-08'` into indexed range boundary comparison `WHERE ordered_at >= '2026-08-01' AND ordered_at < '2026-09-01'`.  
  > 2. Replace whole-table row counting `SELECT COUNT(*) > 0 WHERE user_id = ...` with short-circuit boolean evaluation `SELECT EXISTS(SELECT 1 FROM ...)`.
* 🚀 **실행 러너:** `python3 level-04-tuning-explain/run.py`

---

## 🛠️ 실습 과제 (Hands-On Exercises)

> ✅ **자동 채점 & 정답:** 과제를 풀고 [`exercises/check.py`](./exercises/README.md)로 채점하세요. 정답과 해설은 [`exercises/solutions/`](./exercises/solutions/ANSWERS.md)에 있습니다.

1. **[Exercise 1 - Level 1: Category Top-N Filter]**  
   * **Task:** Modify [02_window_ranking_dedup.sql](./level-01-basic-analysis/02_window_ranking_dedup.sql) to filter and return only the top 2 highest revenue products per category (`ranking <= 2`).
2. **[Exercise 2 - Level 2: Inactivity Threshold Experiment]**  
   * **Task:** In [01_sessionization_gaps.sql](./level-02-business-patterns/01_sessionization_gaps.sql), change the session inactivity threshold from 30 minutes (1800s) to 10 minutes (600s). Compare how the total number of partitioned sessions changes.
3. **[Exercise 3 - Level 3: Point-in-Time Snapshot Query]**  
   * **Task:** Using [02_scd_type2_dimension.sql](./level-03-pipeline-idempotency/02_scd_type2_dimension.sql), write a historical snapshot query to retrieve all users' membership tiers and addresses exactly as they were on `2026-06-01` (`WHERE '2026-06-01' BETWEEN start_date AND end_date`).
4. **[Exercise 4 - Level 4: Execution Plan Benchmark]**  
   * **Task:** Execute [03_anti_pattern_refactoring.sql](./level-04-tuning-explain/03_anti_pattern_refactoring.sql) in PostgreSQL using `EXPLAIN (ANALYZE, BUFFERS)`. Compare the exact execution time (ms) and buffer hits between the non-sargable query and the range scan query.

---

## 🎯 기술 면접 & 실무 Q&A (Technical Interview Q&A)

* **Q: What is the exact difference between `ROW_NUMBER()`, `RANK()`, and `DENSE_RANK()` when handling ties?**
  * **A:** When duplicate/tied ordering values occur (e.g., two items tied at $100):
    - `ROW_NUMBER()` assigns strictly unique sequential integers (1, 2, 3) regardless of ties.
    - `RANK()` assigns identical ranks to tied rows and skips subsequent rank numbers (1, 1, 3).
    - `DENSE_RANK()` assigns identical ranks to tied rows without skipping numbers (1, 1, 2).
    - In data engineering deduplication pipelines, you must always use `ROW_NUMBER() = 1` to guarantee exactly one deterministic record is extracted.

* **Q: Why is SCD Type 2 (Slowly Changing Dimension) essential in data warehousing compared to SCD Type 1?**
  * **A:** Overwriting existing records (SCD Type 1) destroys historical context. For example, if a user changes their address from Seoul to Busan, historical orders placed when they lived in Seoul would erroneously be attributed to Busan. SCD Type 2 maintains `start_date`, `end_date`, and `is_current` flags, enabling accurate point-in-time financial and cohort analysis.

* **Q: Why does wrapping a column inside a function in the `WHERE` clause prevent B-Tree index utilization?**
  * **A:** B-Tree indexes store and sort values based on the raw, unmodified column values. When a predicate is written as `WHERE TO_CHAR(ordered_at, 'YYYY-MM') = '2026-08'`, the query optimizer cannot navigate the B-Tree directly because it must apply the function to every single row in the table, degrading the operation into an expensive `Seq Scan` (Full Table Scan). To ensure index range scans (sargable queries), transform the predicate into raw column boundary comparisons: `WHERE ordered_at >= '2026-08-01' AND ordered_at < '2026-09-01'`.
