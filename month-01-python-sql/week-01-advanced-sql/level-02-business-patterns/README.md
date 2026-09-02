# 🟡 Level 2: 실무 비즈니스 로직 패턴 (Business Logic Patterns)

> **핵심 주제:** 웹 로그 세션화(Sessionization), 코호트 리텐션(Cohort Retention), 다차원 계층 집계(`ROLLUP` & `GROUPING`), 퍼널 전환율(Funnel Conversion), 이동 평균 & 성장률(Moving Average & Growth Rate)

---

## 📚 학습 개요 (Introduction)

### 이 레벨에서 배우는 것

Level 1에서 익힌 CTE와 윈도우 함수를 **실제 비즈니스 시나리오**에 적용합니다. 이 레벨의 패턴들은 데이터 엔지니어링 면접과 실무에서 가장 빈번하게 등장하는 문제 유형입니다.

| 패턴 | 비즈니스 질문 | 사용되는 곳 |
|------|-------------|-------------|
| **이벤트 세션화** | "유저의 웹 방문을 세션 단위로 어떻게 묶을까?" | GA4, Amplitude, Mixpanel 등 웹/앱 분석 |
| **코호트 리텐션** | "6월에 가입한 유저 중 8월에도 활성인 비율은?" | 서비스 성장 지표, 투자 보고서 |
| **ROLLUP 다차원 집계** | "상세 → 소계 → 총계를 한 쿼리로 뽑을 수 있나?" | 경영진 매출 리포트, BI 대시보드 |
| **퍼널 전환율** | "페이지 조회부터 구매까지 각 단계 전환율은?" | 마케팅 캠페인 ROI 분석 |
| **이동 평균 & 성장률** | "최근 7일 추세는? 전주 대비 성장률은?" | 재무/매출 시계열 리포트 |

### Level 1과의 연결

| Level 1에서 배운 것 | Level 2에서 적용하는 방법 |
|---------------------|-------------------------|
| CTE 파이프라인 | 세션화·코호트·퍼널 등 **다단계 CTE 체이닝** |
| `LAG()` / `LEAD()` | 이벤트 간 시간 간격 → **세션 분할**, `LAG(col, 7)` → **WoW 성장률** |
| `SUM() OVER (… ROWS BETWEEN)` | **누적 세션 번호 생성**, **7일 이동 평균** |
| `ROW_NUMBER()` | 퍼널 단계 매핑, 코호트 식별 |

---

## 🧠 핵심 개념 해설 (Concept Guide)

### 1. 이벤트 세션화 (Event Sessionization)

#### 세션(Session)이란?

웹/앱 분석에서 **세션**은 사용자의 연속된 활동 묶음입니다. 일반적으로 **30분 이상 비활성(Inactivity)** 상태가 되면 기존 세션을 종료하고 새로운 세션을 시작합니다.

```
user_A의 이벤트 타임라인:
09:00 page_view ─┐
09:05 click      │ Session 1 (12분)
09:12 add_cart  ─┘
      ~~~ 35분 비활성 (> 30분 임계값) ~~~
09:47 page_view ─┐
09:55 purchase  ─┘ Session 2 (8분)
```

#### SQL로 세션 분할하는 4단계

```
Step 1: LAG()로 직전 이벤트 시각 가져오기
Step 2: 시간 간격 ≥ 30분 OR 첫 이벤트 → is_new_session = 1
Step 3: SUM(is_new_session) OVER (… ORDER BY event_time) → 누적 세션 번호
Step 4: GROUP BY session_id → 세션별 지표 집계
```

#### 함수 자체 이해하기: `LAG()`

`LAG(컬럼)`은 현재 행을 기준으로 바로 앞 행의 값을 가져옵니다. 첫 번째 행은 앞 행이 없으므로 `NULL`을 반환합니다.

```sql
WITH numbers (number) AS (
    VALUES (10), (20), (30)
)
SELECT
    number,
    LAG(number) OVER (ORDER BY number) AS previous_number
FROM numbers;
```

실행 결과:

| `number` | `previous_number` |
|---------:|------------------:|
| 10 | `NULL` |
| 20 | 10 |
| 30 | 20 |

#### 함수 자체 이해하기: `SUM() OVER`

집계 함수 `SUM()`에 `OVER`를 사용하면 행을 하나로 합치지 않고 각 행에 누적 합계를 표시할 수 있습니다.

```sql
WITH numbers (number) AS (
    VALUES (10), (20), (30)
)
SELECT
    number,
    SUM(number) OVER (
        ORDER BY number
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS running_total
FROM numbers;
```

실행 결과:

| `number` | `running_total` |
|---------:|----------------:|
| 10 | 10 |
| 20 | 30 |
| 30 | 60 |

> **실무 참고:** Google Analytics 4(GA4)는 기본 세션 타임아웃을 30분으로 설정합니다. Amplitude는 기본 5분이지만 커스텀 가능합니다.

---

### 2. 코호트 리텐션 매트릭스 (Cohort Retention Matrix)

#### 코호트(Cohort)란?

**동일한 시점에 유입된 사용자 그룹**입니다. 월별 코호트 리텐션은 "6월에 가입한 유저 100명 중 7월에도 접속한 유저가 몇 명인가?"를 측정합니다.

#### 리텐션 매트릭스 예시

| 코호트 | M0 (가입) | M1 | M2 |
|--------|-----------|------|------|
| 2026-06 | 3명 (100%) | 2명 (66.7%) | 1명 (33.3%) |
| 2026-07 | 2명 (100%) | 1명 (50.0%) | — |

#### 핵심 로직

```sql
-- month_index 계산: 가입 월로부터 몇 개월 경과했는지
(EXTRACT(YEAR FROM active_date) - EXTRACT(YEAR FROM first_date)) * 12 +
(EXTRACT(MONTH FROM active_date) - EXTRACT(MONTH FROM first_date)) AS month_index

-- 피벗 집계: CASE WHEN으로 월별 컬럼 생성
COUNT(DISTINCT CASE WHEN month_index = 0 THEN user_id END) AS m0_active,
COUNT(DISTINCT CASE WHEN month_index = 1 THEN user_id END) AS m1_active
```

#### 함수 자체 이해하기: `EXTRACT()`

`EXTRACT(단위 FROM 날짜)`는 날짜나 시간에서 연도, 월, 일처럼 원하는 부분을 숫자로 꺼냅니다.

```sql
SELECT
    EXTRACT(YEAR FROM DATE '2026-09-02') AS year_value,
    EXTRACT(MONTH FROM DATE '2026-09-02') AS month_value,
    EXTRACT(DAY FROM DATE '2026-09-02') AS day_value;
```

실행 결과:

| `year_value` | `month_value` | `day_value` |
|-------------:|--------------:|------------:|
| 2026 | 9 | 2 |

#### 함수 자체 이해하기: `COUNT(DISTINCT CASE WHEN ...)`

`CASE WHEN`으로 조건에 맞는 값만 남기고, `COUNT(DISTINCT ...)`로 중복을 제거한 개수를 셉니다. 조건에 맞지 않아 `NULL`이 된 값은 `COUNT`에서 제외됩니다.

```sql
WITH scores (name, passed) AS (
    VALUES
        ('민수', true),
        ('민수', true),
        ('지수', true),
        ('철수', false)
)
SELECT
    COUNT(DISTINCT CASE WHEN passed THEN name END) AS passed_people
FROM scores;
```

실행 결과:

| `passed_people` |
|----------------:|
| 2 |

> **왜 중요한가?** 리텐션은 서비스의 **제품-시장 적합성(Product-Market Fit)**을 판단하는 가장 중요한 지표입니다. 투자자와 경영진이 가장 먼저 보는 차트가 코호트 리텐션 곡선입니다.

---

### 3. GROUP BY ROLLUP & GROUPING — 다차원 계층 집계

#### ROLLUP이란?

`GROUP BY ROLLUP (A, B)`은 **3가지 집계 수준**을 한 번에 생성합니다:

| 수준 | GROUP BY 기준 | 의미 |
|------|---------------|------|
| 상세 | `(A, B)` | 지역별 + 카테고리별 매출 |
| 소계 | `(A)` | 지역별 전체 카테고리 합계 |
| 총계 | `()` | 전사 전체 합계 |

#### GROUPING() 함수

`ROLLUP`이 만든 소계/총계 행에서 `NULL`이 나오면, 이것이 "실제 NULL 데이터"인지 "소계/총계 행이라서 NULL"인지 구분할 수 없습니다. `GROUPING()` 함수가 이를 해결합니다:

```sql
GROUPING(region) = 1   -- region이 ROLLUP에 의해 집계된 행 (= 총계)
GROUPING(category) = 1 -- category가 ROLLUP에 의해 집계된 행 (= 소계 or 총계)
```

#### 함수 자체 이해하기: `ROLLUP`과 `GROUPING()`

`ROLLUP(A, B)`는 `(A, B)` 상세, `(A)` 소계, 전체 총계를 차례로 만듭니다. `GROUPING(컬럼)`은 해당 컬럼이 소계나 총계를 만들기 위해 집계된 행이면 `1`, 상세 행이면 `0`을 반환합니다.

```sql
WITH sample_sales (team, item, amount) AS (
    VALUES
        ('A', '연필', 100),
        ('A', '공책', 200),
        ('B', '연필', 150)
)
SELECT
    team,
    item,
    SUM(amount) AS total_amount,
    GROUPING(team) AS team_grouped,
    GROUPING(item) AS item_grouped
FROM sample_sales
GROUP BY ROLLUP (team, item)
ORDER BY GROUPING(team), team, GROUPING(item), item;
```

실행 결과:

| `team` | `item` | `total_amount` | `team_grouped` | `item_grouped` |
|:------:|:------:|---------------:|---------------:|---------------:|
| A | 공책 | 200 | 0 | 0 |
| A | 연필 | 100 | 0 | 0 |
| A | `NULL` | 300 | 0 | 1 |
| B | 연필 | 150 | 0 | 0 |
| B | `NULL` | 150 | 0 | 1 |
| `NULL` | `NULL` | 450 | 1 | 1 |

---

### 4. 퍼널 전환율 분석 (Funnel Conversion)

#### 퍼널이란?

사용자가 최종 목표(구매, 회원가입 등)에 도달하기까지의 **단계별 흐름**입니다. 각 단계에서 이탈하는 유저 수를 정량화하여 병목 구간을 찾습니다.

```
page_view (100%) → click_banner (50%) → add_to_cart (25%) → purchase (10%)
                      ↓ 50% 이탈           ↓ 50% 이탈         ↓ 60% 이탈
```

#### 전환율 2가지

| 전환율 유형 | 계산 방법 | 의미 |
|------------|-----------|------|
| **시작 대비** (from start) | `해당 단계 유저 / 1단계 유저 × 100` | 전체 퍼널의 효율 |
| **직전 대비** (from prev) | `해당 단계 유저 / 직전 단계 유저 × 100` | 각 단계 간 이탈률 |

#### 핵심 윈도우 함수

```sql
-- 1단계 유저 수 (전체 기준점)
FIRST_VALUE(unique_users) OVER (ORDER BY step_number) AS step1_users

-- 직전 단계 유저 수
LAG(unique_users) OVER (ORDER BY step_number) AS prev_step_users
```

#### 함수 자체 이해하기: `FIRST_VALUE()`

`FIRST_VALUE(컬럼)`은 윈도우 정렬 결과의 첫 번째 값을 각 행에 반환합니다.

```sql
WITH prices (day_number, price) AS (
    VALUES (1, 100), (2, 120), (3, 90)
)
SELECT
    day_number,
    price,
    FIRST_VALUE(price) OVER (ORDER BY day_number) AS first_price
FROM prices;
```

실행 결과:

| `day_number` | `price` | `first_price` |
|-------------:|--------:|--------------:|
| 1 | 100 | 100 |
| 2 | 120 | 100 |
| 3 | 90 | 100 |

> 이 섹션의 `LAG()`는 앞의 [함수 자체 이해하기: `LAG()`](#함수-자체-이해하기-lag) 예시와 동작이 같습니다.

---

### 5. 이동 평균 & WoW 성장률 (Moving Average & Week-over-Week Growth)

#### 이동 평균 (Moving Average)

일별 매출의 **단기 노이즈를 제거**하고 추세를 파악하기 위해 최근 N일 평균을 구합니다.

```sql
-- 7일 이동 평균 (당일 포함 직전 7일)
AVG(revenue) OVER (
    PARTITION BY channel
    ORDER BY rev_date
    ROWS BETWEEN 6 PRECEDING AND CURRENT ROW  -- 6 + 현재 = 7일
) AS avg_7d
```

#### 함수 자체 이해하기: 이동 `AVG()`

`AVG() OVER`에 `ROWS BETWEEN` 프레임을 지정하면 현재 행 주변의 정해진 행만 평균에 포함할 수 있습니다. 아래 예시는 현재 행과 바로 앞 2개 행의 이동 평균을 구합니다.

```sql
WITH numbers (position, number) AS (
    VALUES (1, 10), (2, 20), (3, 30), (4, 40)
)
SELECT
    position,
    number,
    ROUND(AVG(number) OVER (
        ORDER BY position
        ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    ), 1) AS moving_average
FROM numbers;
```

실행 결과:

| `position` | `number` | `moving_average` |
|-----------:|---------:|-----------------:|
| 1 | 10 | 10.0 |
| 2 | 20 | 15.0 |
| 3 | 30 | 20.0 |
| 4 | 40 | 30.0 |

> **`ROWS BETWEEN 6 PRECEDING AND CURRENT ROW`** — "6 PRECEDING"이 6일 전이 아니라 **6행 전**임에 주의하세요. 데이터에 빈 날짜가 있으면 `RANGE` 프레임 또는 날짜 보간이 필요할 수 있습니다.

#### WoW 성장률 (Week-over-Week Growth Rate)

```sql
-- 7일 전 매출 가져오기
LAG(revenue, 7) OVER (PARTITION BY channel ORDER BY rev_date) AS revenue_7d_ago

-- 성장률 계산
ROUND((revenue - revenue_7d_ago) * 100.0 / revenue_7d_ago, 1) || '%'
```

#### 함수 자체 이해하기: `LAG(컬럼, 간격)`

`LAG(컬럼, 간격)`의 두 번째 인수는 몇 행 앞의 값을 가져올지 지정합니다. 아래 예시의 `LAG(number, 2)`는 2행 앞의 값을 반환합니다.

```sql
WITH numbers (position, number) AS (
    VALUES (1, 10), (2, 20), (3, 30), (4, 40)
)
SELECT
    position,
    number,
    LAG(number, 2) OVER (ORDER BY position) AS two_rows_before
FROM numbers;
```

실행 결과:

| `position` | `number` | `two_rows_before` |
|-----------:|---------:|------------------:|
| 1 | 10 | `NULL` |
| 2 | 20 | `NULL` |
| 3 | 30 | 10 |
| 4 | 40 | 20 |

---

## 🗄️ 실습 데이터베이스 스키마 (`00_seed_dummy_data.sql`)

| 테이블 | 설명 | 주요 컬럼 |
|--------|------|-----------|
| `user_web_events` | 웹 클릭스트림 로그 | `event_id`, `user_id`, `event_name`, `event_time` |
| `user_daily_logins` | 일별 로그인 이력 | `user_id`, `active_date` |
| `regional_sales` | 지역/카테고리별 매출 | `region`, `category`, `amount` |
| `daily_revenue` | 일별 매출 실적 | `rev_date`, `channel`, `revenue` |

---

## 📋 문제 (Problem Statements)

---

### 📄 문제 01 — 30분 비활성 기준 이벤트 세션화 (Sessionization)

> **파일:** [`01_sessionization_gaps.sql`](./01_sessionization_gaps.sql)

#### 문제

웹 로그 분석 시스템에서는 사용자의 연속된 활동을 하나의 세션으로 묶어 분석합니다. `user_web_events` 테이블의 클릭스트림 이벤트를 사용자별 세션으로 구분하고, 각 세션의 활동 지표를 집계하려고 합니다.

#### 문제 조건

1. 같은 사용자의 첫 번째 이벤트는 새로운 세션의 시작입니다.
2. 같은 사용자의 직전 이벤트와 현재 이벤트 사이의 간격이 **30분(1800초) 이상**이면 새로운 세션의 시작입니다.
3. 직전 이벤트 시각은 `LAG()`로 구하세요.
4. 사용자별 세션 번호는 새로운 세션 여부를 나타내는 값의 누적 합계로 구하세요.
5. `session_id`는 `user_id || '_S' || 세션번호` 형식으로 생성하세요. 예: `user_A_S1`
6. 최종 결과는 `session_start_time`을 기준으로 오름차순 정렬하세요.

#### 📊 출력 컬럼
| 컬럼 | 설명 |
|------|------|
| `session_id` | 유저별 고유 세션 식별자 |
| `user_id` | 사용자 ID |
| `event_count` | 세션 내 총 이벤트 건수 |
| `session_start_time` | 세션 시작 시각 (`MIN`) |
| `session_end_time` | 세션 종료 시각 (`MAX`) |
| `session_duration_seconds` | 세션 체류 시간 (초, `ROUND`) |

위 조건을 만족하도록 사용자별 이벤트를 세션 단위로 분할하고, 각 세션의 이벤트 수, 시작 시각, 종료 시각, 체류 시간을 구하세요.

<details>
<summary><strong>정답 및 해설</strong></summary>

#### 정답

```sql
WITH event_intervals AS (
    SELECT
        event_id,
        user_id,
        event_name,
        event_time,
        LAG(event_time) OVER (
            PARTITION BY user_id
            ORDER BY event_time
        ) AS prev_event_time
    FROM user_web_events
),
session_starts AS (
    SELECT
        event_id,
        user_id,
        event_name,
        event_time,
        CASE
            WHEN prev_event_time IS NULL THEN 1
            WHEN EXTRACT(EPOCH FROM (event_time - prev_event_time)) >= 1800 THEN 1
            ELSE 0
        END AS is_new_session
    FROM event_intervals
),
sessionized_events AS (
    SELECT
        event_id,
        user_id,
        event_name,
        event_time,
        user_id || '_S' || SUM(is_new_session) OVER (
            PARTITION BY user_id
            ORDER BY event_time
        ) AS session_id
    FROM session_starts
)
SELECT
    session_id,
    user_id,
    COUNT(event_id) AS event_count,
    MIN(event_time) AS session_start_time,
    MAX(event_time) AS session_end_time,
    ROUND(
        EXTRACT(EPOCH FROM (MAX(event_time) - MIN(event_time)))
    ) AS session_duration_seconds
FROM sessionized_events
GROUP BY session_id, user_id
ORDER BY session_start_time ASC;
```

#### 해설

1. `event_intervals`에서 사용자별 이벤트를 시간순으로 정렬하고 `LAG()`로 직전 이벤트 시각을 가져옵니다.
2. `session_starts`에서 첫 이벤트이거나 시간 간격이 1800초 이상인 행에 `1`을 부여합니다.
3. `sessionized_events`에서 `is_new_session`의 누적 합계를 계산하면 사용자별 세션 번호가 됩니다.
4. 마지막으로 세션별 이벤트 수와 시작·종료 시각을 집계하고 두 시각의 차이를 초 단위로 변환합니다.

</details>

---

### 📄 문제 02 — 월별 유입 코호트 & 리텐션 매트릭스 (Cohort Retention)

> **파일:** [`02_retention_cohort.sql`](./02_retention_cohort.sql)

#### 문제

서비스의 신규 사용자 잔존율을 분석하기 위해 월별 코호트 리텐션 매트릭스를 만들려고 합니다. `user_daily_logins` 테이블에는 사용자의 일별 로그인 이력이 저장되어 있습니다.

#### 문제 조건

1. 사용자의 최초 로그인 날짜가 속한 월을 해당 사용자의 유입 코호트로 정의하세요.
2. `cohort_month`는 `'YYYY-MM'` 형식으로 표시하세요.
3. 각 로그인 월이 최초 로그인 월로부터 몇 개월 후인지 `month_index`로 계산하세요. 최초 로그인 월은 M0, 다음 달은 M1, 다다음 달은 M2입니다.
4. 같은 사용자가 같은 달에 여러 번 로그인해도 활성 사용자 수에는 한 번만 포함하세요.
5. M1과 M2 잔존율은 최초 유입 사용자 수를 기준으로 계산하고 소수점 첫째 자리까지 반올림한 뒤 `%`를 붙이세요.
6. 최종 결과는 `cohort_month`를 기준으로 오름차순 정렬하세요.

다음 지표를 코호트별 피벗 형태로 출력합니다.

| 지표 | 설명 |
|------|------|
| `m0_initial_users` | 코호트별 최초 유입 유저 수 |
| `m0_active` | M0 월 고유 활성 유저 수 |
| `m1_active` | M1 월 고유 활성 유저 수 |
| `m1_retention_rate` | M1 잔존율 (%, 소수 첫째 자리 반올림) |
| `m2_active` | M2 월 고유 활성 유저 수 |
| `m2_retention_rate` | M2 잔존율 (%, 소수 첫째 자리 반올림) |

위 조건을 만족하도록 `cohort_month`, `m0_initial_users`, `m0_active`, `m1_active`, `m1_retention_rate`, `m2_active`, `m2_retention_rate` 값을 구하세요.

<details>
<summary><strong>정답 및 해설</strong></summary>

#### 정답

```sql
WITH user_first_activity AS (
    SELECT
        user_id,
        MIN(active_date) AS first_date,
        TO_CHAR(MIN(active_date), 'YYYY-MM') AS cohort_month
    FROM user_daily_logins
    GROUP BY user_id
),
user_monthly_activity AS (
    SELECT
        first_activity.cohort_month,
        logins.user_id,
        (EXTRACT(YEAR FROM logins.active_date) - EXTRACT(YEAR FROM first_activity.first_date)) * 12
            + EXTRACT(MONTH FROM logins.active_date)
            - EXTRACT(MONTH FROM first_activity.first_date) AS month_index
    FROM user_daily_logins AS logins
    JOIN user_first_activity AS first_activity
        ON logins.user_id = first_activity.user_id
    GROUP BY
        first_activity.cohort_month,
        logins.user_id,
        month_index
),
cohort_sizes AS (
    SELECT
        cohort_month,
        COUNT(DISTINCT user_id) AS cohort_user_count
    FROM user_first_activity
    GROUP BY cohort_month
)
SELECT
    activity.cohort_month,
    sizes.cohort_user_count AS m0_initial_users,
    COUNT(DISTINCT CASE WHEN activity.month_index = 0 THEN activity.user_id END) AS m0_active,
    COUNT(DISTINCT CASE WHEN activity.month_index = 1 THEN activity.user_id END) AS m1_active,
    ROUND(
        COUNT(DISTINCT CASE WHEN activity.month_index = 1 THEN activity.user_id END)
            * 100.0 / sizes.cohort_user_count,
        1
    ) || '%' AS m1_retention_rate,
    COUNT(DISTINCT CASE WHEN activity.month_index = 2 THEN activity.user_id END) AS m2_active,
    ROUND(
        COUNT(DISTINCT CASE WHEN activity.month_index = 2 THEN activity.user_id END)
            * 100.0 / sizes.cohort_user_count,
        1
    ) || '%' AS m2_retention_rate
FROM user_monthly_activity AS activity
JOIN cohort_sizes AS sizes
    ON activity.cohort_month = sizes.cohort_month
GROUP BY activity.cohort_month, sizes.cohort_user_count
ORDER BY activity.cohort_month ASC;
```

#### 해설

1. `user_first_activity`에서 사용자별 최초 로그인 날짜와 코호트 월을 구합니다.
2. `user_monthly_activity`에서 연도 차이에 12를 곱하고 월 차이를 더해 `month_index`를 계산합니다.
3. 월별 중복 로그인을 제거하기 위해 사용자, 코호트, `month_index` 단위로 그룹화합니다.
4. 조건부 `COUNT(DISTINCT ...)`로 M0, M1, M2 활성 사용자 수를 각각 집계하고 코호트 크기로 나누어 잔존율을 계산합니다.

</details>

---

### 📄 문제 03 — 다차원 계층 집계 (ROLLUP & GROUPING)

> **파일:** [`03_multidim_rollup_cube.sql`](./03_multidim_rollup_cube.sql)

#### 문제

경영진 보고용 매출 리포트에서 지역·카테고리별 상세 매출, 지역별 소계, 전사 총계를 함께 보여 주려고 합니다. 매출 원천 데이터는 `regional_sales` 테이블에 저장되어 있습니다.

#### 문제 조건

1. `GROUP BY ROLLUP (region, category)`과 `GROUPING()`을 사용하세요.
2. `UNION ALL`은 사용하지 마세요.
3. 매출 합계는 `total_sales`, 집계 수준은 `agg_level`이라는 별칭을 사용하세요.
4. 집계 수준과 표시값은 다음 기준을 따르세요.

| 수준 | `agg_level` | `region` 표시 | `category` 표시 |
|------|-------------|---------------|-----------------|
| 상세 | `'DETAIL'` | 원본 값 | 원본 값 |
| 소계 | `'SUBTOTAL'` | 원본 값 | `'--- ALL CATEGORIES ---'` |
| 총계 | `'TOTAL'` | `'=== ALL REGIONS ==='` | `'=== GRAND TOTAL ==='` |

5. 결과는 각 지역의 상세 내역 다음에 해당 지역 소계가 나오고, 마지막에 전사 총계가 나오도록 정렬하세요.

위 조건을 만족하도록 `region`, `category`, `total_sales`, `agg_level` 값을 구하세요.

<details>
<summary><strong>정답 및 해설</strong></summary>

#### 정답

```sql
SELECT
    CASE
        WHEN GROUPING(region) = 1 THEN '=== ALL REGIONS ==='
        ELSE region
    END AS region,
    CASE
        WHEN GROUPING(region) = 1 THEN '=== GRAND TOTAL ==='
        WHEN GROUPING(category) = 1 THEN '--- ALL CATEGORIES ---'
        ELSE category
    END AS category,
    SUM(amount) AS total_sales,
    CASE
        WHEN GROUPING(region) = 1 THEN 'TOTAL'
        WHEN GROUPING(category) = 1 THEN 'SUBTOTAL'
        ELSE 'DETAIL'
    END AS agg_level
FROM regional_sales
GROUP BY ROLLUP (region, category)
ORDER BY
    GROUPING(region) ASC,
    region ASC,
    GROUPING(category) ASC,
    category ASC;
```

#### 해설

1. `ROLLUP(region, category)`은 `(region, category)`, `(region)`, `()`의 세 집계 수준을 생성합니다.
2. `GROUPING(category) = 1`인 행은 지역별 소계이고, `GROUPING(region) = 1`인 행은 전사 총계입니다.
3. `GROUPING()` 결과로 집계 행을 판별하므로 원본 데이터에 실제 `NULL`이 있어도 소계·총계 행과 구분할 수 있습니다.
4. `ORDER BY`에서도 `GROUPING()`을 사용해 상세와 지역 소계를 먼저 배치하고 전사 총계를 마지막에 배치합니다.

</details>

---

### 📄 문제 04 — 이벤트 퍼널 전환율 분석 (Funnel Conversion)

> **파일:** [`04_funnel_conversion.sql`](./04_funnel_conversion.sql)

#### 문제

마케팅팀에서 웹사이트 사용자의 구매 여정을 분석하려고 합니다. `user_web_events` 테이블의 클릭스트림 로그를 사용해 단계별 전환 퍼널을 구성합니다.

#### 문제 조건

1. 퍼널 단계는 다음 순서로 정의하세요.

| step_number | step_name | 설명 |
|-------------|-----------|------|
| 1 | `page_view` | 페이지 조회 |
| 2 | `click_banner` | 배너 클릭 |
| 3 | `add_to_cart` | 장바구니 담기 |
| 4 | `purchase` | 구매 완료 |

2. 퍼널 단계는 하드코딩한 `VALUES` 목록 또는 `CASE` 식으로 정의하세요.
3. 각 단계에 도달한 고유 사용자 수를 `unique_users`로 집계하세요.
4. 1단계 사용자 수 대비 각 단계의 전환율을 `conversion_from_start`로 계산하세요.
5. 직전 단계 사용자 수 대비 현재 단계의 전환율을 `conversion_from_prev`로 계산하세요. 1단계 값은 `100.0%`입니다.
6. 전환율은 소수점 첫째 자리까지 반올림한 뒤 `%`를 붙이세요.
7. 분모가 0인 경우 오류가 발생하지 않도록 처리하세요.
8. 최종 결과는 `step_number`를 기준으로 오름차순 정렬하세요.

#### 📊 출력 컬럼
| 컬럼 | 설명 |
|------|------|
| `step_number` | 퍼널 단계 번호 (1~4) |
| `step_name` | 이벤트명 |
| `unique_users` | 해당 단계 도달 고유 유저 수 |
| `conversion_from_start` | 1단계 대비 전환율 (%) |
| `conversion_from_prev` | 직전 단계 대비 전환율 (%) |

위 조건을 만족하도록 퍼널 단계별 `step_number`, `step_name`, `unique_users`, `conversion_from_start`, `conversion_from_prev` 값을 구하세요.

<details>
<summary><strong>정답 및 해설</strong></summary>

#### 정답

```sql
WITH funnel_steps (step_number, step_name) AS (
    VALUES
        (1, 'page_view'),
        (2, 'click_banner'),
        (3, 'add_to_cart'),
        (4, 'purchase')
),
event_user_counts AS (
    SELECT
        steps.step_number,
        steps.step_name,
        COUNT(DISTINCT events.user_id) AS unique_users
    FROM funnel_steps AS steps
    LEFT JOIN user_web_events AS events
        ON steps.step_name = events.event_name
    GROUP BY steps.step_number, steps.step_name
),
funnel_metrics AS (
    SELECT
        step_number,
        step_name,
        unique_users,
        FIRST_VALUE(unique_users) OVER (
            ORDER BY step_number
        ) AS first_step_users,
        LAG(unique_users) OVER (
            ORDER BY step_number
        ) AS previous_step_users
    FROM event_user_counts
)
SELECT
    step_number,
    step_name,
    unique_users,
    ROUND(unique_users * 100.0 / NULLIF(first_step_users, 0), 1) || '%'
        AS conversion_from_start,
    CASE
        WHEN previous_step_users IS NULL THEN '100.0%'
        ELSE ROUND(unique_users * 100.0 / NULLIF(previous_step_users, 0), 1) || '%'
    END AS conversion_from_prev
FROM funnel_metrics
ORDER BY step_number ASC;
```

#### 해설

1. `funnel_steps`에서 분석할 네 단계를 정의합니다. `LEFT JOIN`을 사용하므로 도달한 사용자가 없는 단계도 결과에 포함됩니다.
2. `COUNT(DISTINCT user_id)`로 각 단계의 고유 사용자 수를 집계합니다.
3. `FIRST_VALUE()`로 1단계 사용자 수를 모든 행에 제공하고 `LAG()`로 직전 단계 사용자 수를 가져옵니다.
4. `NULLIF(분모, 0)`은 사용자 수가 0일 때 0으로 나누는 오류를 방지합니다.

</details>

---

### 📄 문제 05 — 채널별 7일 이동 평균 & 전주 대비 성장률 (Moving Average & WoW Growth)

> **파일:** [`05_moving_avg_growth.sql`](./05_moving_avg_growth.sql)

#### 문제

재무팀에서 채널별 일별 매출의 단기 추세와 주간 성장세를 파악하려고 합니다. `daily_revenue` 테이블을 사용해 7일 이동 평균과 전주 대비 성장률을 포함한 시계열 리포트를 만듭니다.

#### 문제 조건

1. 채널별로 `rev_date` 오름차순의 윈도우를 구성하세요.
2. `avg_7d`는 현재 행과 앞선 6개 행을 포함한 평균으로 계산하고 정수로 반올림하세요.
3. 윈도우 프레임은 `ROWS BETWEEN 6 PRECEDING AND CURRENT ROW`를 사용하세요.
4. `revenue_7d_ago`는 `LAG(revenue, 7)`로 구하세요. 앞선 7번째 행이 없으면 `NULL`로 표시하세요.
5. `wow_growth_rate`는 `(당일 매출 - 7일 전 매출) * 100.0 / 7일 전 매출`로 계산하고 소수점 첫째 자리까지 반올림한 뒤 `%`를 붙이세요.
6. 7일 전 매출이 없거나 0이면 `wow_growth_rate`를 `NULL`로 표시하세요.
7. 최종 결과는 `channel`, `rev_date`를 기준으로 오름차순 정렬하세요.

#### 📊 출력 컬럼
| 컬럼 | 설명 |
|------|------|
| `rev_date` | 매출 일자 |
| `channel` | 매출 채널 |
| `revenue` | 당일 매출 |
| `avg_7d` | 7일 이동 평균 (정수 반올림) |
| `revenue_7d_ago` | 7일 전 매출 (`LAG 7`) |
| `wow_growth_rate` | 전주 대비 성장률 (%, 또는 `NULL`) |

위 조건을 만족하도록 `rev_date`, `channel`, `revenue`, `avg_7d`, `revenue_7d_ago`, `wow_growth_rate` 값을 구하세요.

<details>
<summary><strong>정답 및 해설</strong></summary>

#### 정답

```sql
WITH revenue_metrics AS (
    SELECT
        rev_date,
        channel,
        revenue,
        ROUND(AVG(revenue) OVER (
            PARTITION BY channel
            ORDER BY rev_date
            ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
        )) AS avg_7d,
        LAG(revenue, 7) OVER (
            PARTITION BY channel
            ORDER BY rev_date
        ) AS revenue_7d_ago
    FROM daily_revenue
)
SELECT
    rev_date,
    channel,
    revenue,
    avg_7d,
    revenue_7d_ago,
    CASE
        WHEN revenue_7d_ago IS NULL OR revenue_7d_ago = 0 THEN NULL
        ELSE ROUND(
            (revenue - revenue_7d_ago) * 100.0 / revenue_7d_ago,
            1
        ) || '%'
    END AS wow_growth_rate
FROM revenue_metrics
ORDER BY channel ASC, rev_date ASC;
```

#### 해설

1. `AVG()`의 윈도우 프레임에 현재 행과 앞선 6개 행을 포함해 최대 7개 행의 이동 평균을 계산합니다.
2. `LAG(revenue, 7)`은 같은 채널에서 현재 행보다 7행 앞선 매출을 반환합니다.
3. CTE에서 윈도우 함수 결과를 먼저 계산하면 최종 쿼리에서 `revenue_7d_ago`를 반복하지 않고 성장률 계산에 사용할 수 있습니다.
4. `ROWS`는 날짜가 아니라 행을 기준으로 하므로 누락된 날짜가 있다면 정확히 7일 전 매출과 다를 수 있습니다.

</details>

---

## 🚀 실행 방법 (Execution)

```bash
# Level 2 모든 쿼리 순차 실행 및 결과 출력
python month-01-python-sql/week-01-advanced-sql/level-02-business-patterns/run.py
```

---

## 📖 더 알아보기 (Further Reading)

- [Google Analytics — How Sessions Work](https://support.google.com/analytics/answer/2731565)
- [Amplitude — Retention Analysis](https://amplitude.com/blog/retention-analysis)
- [PostgreSQL 공식 문서 — GROUPING SETS, CUBE, ROLLUP](https://www.postgresql.org/docs/current/queries-table-expressions.html#QUERIES-GROUPING-SETS)
- [Mode Analytics — Funnel Analysis](https://mode.com/blog/funnel-analysis-sql)
