# 🟢 Level 1: 분석 SQL 업그레이드 & 구조화 (Basic Analysis)

> **핵심 주제:** CTE(Common Table Expression)를 활용한 복잡한 쿼리 모듈화, 윈도우 랭킹 함수(`ROW_NUMBER`, `RANK`, `DENSE_RANK`), 시계열 분석(`LAG`, `LEAD`, 누적합)

---

## 📚 학습 개요 (Introduction)

### 이 레벨에서 배우는 것

데이터 엔지니어가 일상적으로 마주하는 **분석 SQL의 3대 핵심 패턴**을 다룹니다:

| 패턴 | 핵심 질문 | 실무 예시 |
|------|-----------|-----------|
| **CTE 모듈화** | "복잡한 쿼리를 어떻게 읽기 쉽게 분리할까?" | 월별 고액 구매자 리포트, 다단계 ETL 변환 |
| **윈도우 순위 함수** | "그룹 내에서 순위를 매기고, 최신 1건만 추출하려면?" | 카테고리별 매출 Top-N, 중복 이벤트 제거 |
| **시계열 증감 & 누적합** | "어제 대비 얼마나 증가했고, 누적은 얼마인가?" | 일별 매출 추이 대시보드, KPI 리포트 |

### 사전 지식 (Prerequisites)

- `SELECT`, `WHERE`, `GROUP BY`, `HAVING`, `ORDER BY`, `JOIN` 기본 문법
- 집계 함수 (`COUNT`, `SUM`, `AVG`, `MIN`, `MAX`)
- 서브쿼리 기초 (`WHERE col IN (SELECT ...)`)

---

## 🧠 핵심 개념 해설 (Concept Guide)

### 1. CTE (Common Table Expression) — `WITH` 절

#### CTE란?

CTE는 쿼리 내에서 **이름이 있는 임시 결과 집합**을 정의하는 문법입니다. 서브쿼리를 중첩하는 대신, 각 단계를 **독립된 블록**으로 분리하여 복잡한 분석 파이프라인을 가독성 높게 작성할 수 있습니다.

#### 기본 문법

```sql
WITH step_1 AS (
    -- 1단계: 원천 데이터 필터링/집계
    SELECT user_id, SUM(amount) AS total
    FROM orders
    GROUP BY user_id
),
step_2 AS (
    -- 2단계: 1단계 결과에 추가 로직 적용
    SELECT * FROM step_1 WHERE total >= 100000
)
-- 최종 SELECT: 2단계 결과를 다른 테이블과 조인
SELECT s.*, u.user_name
FROM step_2 s
JOIN users u ON s.user_id = u.user_id;
```

#### 왜 CTE를 써야 하는가?

| 서브쿼리 방식 ❌ | CTE 방식 ✅ |
|-----------------|-------------|
| 중첩이 깊어질수록 읽기 어려움 | 위→아래 순서로 자연스럽게 읽힘 |
| 같은 결과를 여러 번 쓸 때 복붙 | CTE 이름으로 재참조 가능 |
| 디버깅 시 전체를 실행해야 함 | 각 CTE를 단독으로 실행하여 중간 결과 확인 |

#### 실무 팁

> **dbt(Data Build Tool)** 프로젝트에서는 각 CTE가 하나의 **모델(Model)** 또는 **스테이지(Stage)** 에 대응됩니다. CTE로 쿼리를 분리하는 습관이 곧 dbt 모듈화의 기초입니다.

---

### 2. 윈도우 함수 (Window Functions) — 순위 함수편

#### 윈도우 함수란?

`GROUP BY`가 행을 **하나로 축소**하는 반면, 윈도우 함수는 원본 행을 **유지하면서** 집계/순위/이동 연산을 수행합니다.

```sql
-- GROUP BY: 카테고리별 합계 → 행이 축소됨
SELECT category, SUM(sales_amount) FROM products GROUP BY category;

-- 윈도우 함수: 개별 행은 유지, 카테고리별 합계 컬럼 추가
SELECT product_name, category, sales_amount,
       SUM(sales_amount) OVER (PARTITION BY category) AS category_total
FROM products;
```

#### 핵심 구문 구조

```
함수명() OVER (
    PARTITION BY 그룹_컬럼    -- "어떤 그룹 안에서"
    ORDER BY 정렬_컬럼        -- "어떤 순서로"
)
```

#### 순위 함수 3종 비교

동일 카테고리 내에서 매출 `350000`이 2건 있을 때:

| 함수 | 동점 처리 | 결과 예시 (`350000` 동점 2건) | 사용 시점 |
|------|-----------|-------------------------------|-----------|
| `ROW_NUMBER()` | 동점이어도 무조건 고유 번호 | `1, 2, 3` | 중복 제거, 정확히 1건 추출 |
| `RANK()` | 동점은 같은 순위, 다음 순위 건너뜀 | `1, 1, 3` | 공동 순위 + 다음 순위 반영 |
| `DENSE_RANK()` | 동점은 같은 순위, 다음 순위 연속 | `1, 1, 2` | 공동 순위 + 빈 순위 없이 연속 |

#### 대표적 실무 패턴: `ROW_NUMBER() = 1` 중복 제거

```sql
-- 유저별 가장 최신 주문 1건만 추출 (Deduplication)
WITH ranked AS (
    SELECT *,
           ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY ordered_at DESC) AS rn
    FROM orders
)
SELECT * FROM ranked WHERE rn = 1;
```

> 이 패턴은 CDC(Change Data Capture) 파이프라인에서 동일 PK의 최신 버전만 남기는 **결정적 중복 제거(Deterministic Deduplication)** 에 필수적으로 사용됩니다.

---

### 3. 시계열 분석 — `LAG`, `LEAD`, 누적합

#### LAG와 LEAD

| 함수 | 방향 | 설명 |
|------|------|------|
| `LAG(col, n, default)` | ← 과거 | 현재 행 기준 **n행 이전** 값 |
| `LEAD(col, n, default)` | → 미래 | 현재 행 기준 **n행 이후** 값 |

```sql
-- 전일 매출 가져오기 (없으면 0)
LAG(daily_amount, 1, 0) OVER (ORDER BY order_date)
```

#### 누적 합계 (Running Total)

윈도우 프레임을 지정하여 **첫 번째 행부터 현재 행까지**의 누적 합을 구합니다:

```sql
SUM(daily_amount) OVER (
    ORDER BY order_date
    ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
) AS running_total
```

| 프레임 | 의미 |
|--------|------|
| `UNBOUNDED PRECEDING` | 파티션의 첫 번째 행 |
| `CURRENT ROW` | 현재 행 |
| `N PRECEDING` | 현재 행에서 N행 이전 |
| `UNBOUNDED FOLLOWING` | 파티션의 마지막 행 |

#### 실무 활용 예시

```
일자        매출      전일 매출   전일 대비    누적 매출
2026-08-01  50,000    0          +50,000     50,000
2026-08-02  30,000    50,000     -20,000     80,000
2026-08-03  15,000    30,000     -15,000     95,000
```

---

## 🗄️ 실습 데이터베이스 스키마 (`00_seed_dummy_data.sql`)

| 테이블 | 설명 | 주요 컬럼 |
|--------|------|-----------|
| `users` | 사용자 마스터 | `user_id`, `user_name`, `membership_tier`, `created_at` |
| `orders` | 주문 내역 | `order_id`, `user_id`, `amount`, `ordered_at` |
| `products` | 상품 카테고리/매출 | `product_id`, `product_name`, `category`, `sales_amount` |

---

## 📋 문제 (Problem Statements)

---

### 📄 문제 01 — CTE 기반 다단계 집계 및 쿼리 모듈화

> **파일:** [`01_cte_modularization.sql`](./01_cte_modularization.sql)

#### 📌 상황
당신은 이커머스 플랫폼의 데이터 엔지니어입니다. 마케팅 및 CRM 부서에서 매월 높은 금액을 결제하는 우수 고객을 분석하기 위해 월별 고객 주문 요약 데이터를 요청했습니다.

#### 📝 요구사항
1. `orders` 테이블에서 각 사용자의 **월별** 총 주문 건수(`total_orders`), 총 주문 금액(`total_amount`), 평균 주문 금액(`avg_amount`, 소수점 둘째 자리 반올림)을 집계하세요.
2. 해당 월의 총 주문 금액이 **100,000원 이상**인 고액 구매 고객만 선별하세요.
3. `users` 테이블과 조인하여 고객 정보를 함께 출력하세요.
4. 전체 쿼리를 **CTE(Common Table Expression)** 기반 모듈식 파이프라인으로 구성하세요.

#### 📊 출력 컬럼
| 컬럼 | 설명 |
|------|------|
| `order_month` | 주문 월 (`'YYYY-MM'` 형식) |
| `user_id` | 사용자 ID |
| `user_name` | 사용자명 |
| `membership_tier` | 멤버십 등급 |
| `total_orders` | 월별 총 주문 건수 |
| `total_amount` | 월별 총 주문 금액 |
| `avg_amount` | 월별 평균 주문 금액 (소수점 둘째 자리) |

#### 🔢 정렬
`order_month DESC`, `total_amount DESC`

#### 💡 힌트
- **CTE 1:** `TO_CHAR(ordered_at, 'YYYY-MM')` → `order_month`, `GROUP BY user_id, order_month`
- **CTE 2:** `WHERE total_amount >= 100000` 필터링
- **최종:** `JOIN users` → 고객 정보 합치기

---

### 📄 문제 02 — 윈도우 순위 함수 비교 & 유저별 최신 주문 추출

> **파일:** [`02_window_ranking_dedup.sql`](./02_window_ranking_dedup.sql)

#### 📌 상황
상품 카테고리별 매출 분석 및 데이터 수집 파이프라인의 중복 제거를 위해 다음 **두 가지** 비즈니스 요구사항을 해결해야 합니다.

#### 📝 요구사항

**[Query #1] 순위 함수 비교 분석**
1. `products` 테이블에서 각 카테고리 내 상품별 매출 순위를 `ROW_NUMBER()`, `RANK()`, `DENSE_RANK()` 세 가지로 비교하세요.
2. 동일 카테고리 내에서 매출이 높은 순으로 순위를 부여합니다.

**[Query #2] 결정적 중복 제거 (Deterministic Deduplication)**
1. `orders` 테이블에서 각 사용자별 가장 최신 주문 **1건만** 추출하세요.
2. `ROW_NUMBER() OVER (… ORDER BY ordered_at DESC) = 1` 패턴을 사용합니다.

#### 📊 출력 컬럼

**Query #1:** `category`, `product_name`, `sales_amount`, `row_num`, `rnk`, `dense_rnk`
**Query #2:** `order_id`, `user_id`, `amount`, `ordered_at`

#### 🔢 정렬
- Query #1: `category ASC, sales_amount DESC`
- Query #2: `user_id ASC`

#### 💡 힌트
- `ROW_NUMBER() OVER (PARTITION BY category ORDER BY sales_amount DESC) AS row_num`
- 동점(tie) 처리 방식의 차이를 관찰하세요: `RANK`는 건너뛰고, `DENSE_RANK`는 연속
- 중복 제거: CTE로 `rn = 1` 필터링

---

### 📄 문제 03 — 전일 대비 증감 분석 & 누적 합계

> **파일:** [`03_lead_lag_running_total.sql`](./03_lead_lag_running_total.sql)

#### 📌 상황
재무 및 매출 분석 팀에서 일별 매출 추이와 누적 성장세를 한눈에 파악할 수 있는 **시계열 매출 리포트**를 요청했습니다.

#### 📝 요구사항
1. `orders` 테이블에서 일자별 총 매출액(`daily_amount`)을 집계하세요.
2. `LAG()`로 직전 영업일 매출(`prev_day_amount`)을 구하세요 (없으면 `0`).
3. 전일 대비 매출 증감액(`diff_from_prev`) = 당일 매출 - 전일 매출
4. 첫 영업일부터 당일까지의 **누적 매출**(`running_total_amount`)을 산출하세요.

#### 📊 출력 컬럼
| 컬럼 | 설명 |
|------|------|
| `order_date` | 주문 일자 (`'YYYY-MM-DD'`) |
| `daily_amount` | 당일 총 매출 |
| `prev_day_amount` | 전일 매출 (없으면 0) |
| `diff_from_prev` | 전일 대비 증감액 |
| `running_total_amount` | 누적 매출 합계 |

#### 🔢 정렬
`order_date ASC`

#### ⚠️ 제약조건
- 누적합 프레임: `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`

#### 💡 힌트
- **CTE:** `GROUP BY DATE(ordered_at)` 또는 `TO_CHAR(ordered_at, 'YYYY-MM-DD')` → 일별 집계
- `LAG(daily_amount, 1, 0) OVER (ORDER BY order_date)`
- `SUM(daily_amount) OVER (ORDER BY order_date ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)`

---

## 🚀 실행 방법 (Execution)

```bash
# Level 1 모든 쿼리 순차 실행 및 결과 출력
python month-01-python-sql/week-01-advanced-sql/level-01-basic-analysis/run.py
```

---

## 📖 더 알아보기 (Further Reading)

- [PostgreSQL 공식 문서 — Window Functions](https://www.postgresql.org/docs/current/tutorial-window.html)
- [PostgreSQL 공식 문서 — WITH Queries (CTE)](https://www.postgresql.org/docs/current/queries-with.html)
- [Mode Analytics — SQL Window Functions Tutorial](https://mode.com/sql-tutorial/sql-window-functions/)
