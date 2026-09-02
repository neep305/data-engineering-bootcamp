-- ==============================================================================
-- Level 2 - Practice 02: Monthly Acquisition Cohort & Multi-Month Retention Matrix
-- Standard: PostgreSQL 12+ (Compatible with Snowflake, BigQuery, MySQL, SQLite)
-- ==============================================================================
-- 📋 Problem Statement (서술형 실무 시나리오 지문):
--   서비스 성장 지표를 측정하기 위해 신규 유입 고객의 월별 코호트 리텐션(Cohort Retention Matrix)을 산출하고자 합니다.
--   일별 로그인 이력 테이블(`user_daily_logins`)을 기반으로 각 유저의 최초 로그인 일자가 속한 월을 유입 코호트 월(`cohort_month`, 'YYYY-MM')로 정의하세요.
--   이후 각 유저의 로그인 활동이 최초 유입 월로부터 몇 개월 후(`month_index`: M0=0, M1=1, M2=2...)에 발생했는지를 계산한 뒤,
--   코호트별 최초 유입 유저 수(`m0_initial_users`), M0/M1/M2 월별 고유 활성 유저 수(`m0_active`, `m1_active`, `m2_active`),
--   그리고 최초 유입 유저 대비 잔존율(`m1_retention_rate %`, `m2_retention_rate %`, 소수점 첫째 자리 반올림)을 피벗 형태로 집계하여 `cohort_month ASC` 순으로 정렬하여 출력하세요.
-- ==============================================================================

-- Step 1: Find each user's initial acquisition month (Cohort)
WITH user_first_activity AS (
    SELECT 
        user_id,
        MIN(active_date) AS first_date,
        TO_CHAR(MIN(active_date), 'YYYY-MM') AS cohort_month
    FROM user_daily_logins
    GROUP BY user_id
),
-- Step 2: Compute month offset (month_index) for each subsequent login
user_monthly_activity AS (
    SELECT 
        f.cohort_month,
        l.user_id,
        (EXTRACT(YEAR FROM l.active_date) - EXTRACT(YEAR FROM f.first_date)) * 12 +
        (EXTRACT(MONTH FROM l.active_date) - EXTRACT(MONTH FROM f.first_date)) AS month_index
    FROM user_daily_logins l
    JOIN user_first_activity f ON l.user_id = f.user_id
    GROUP BY f.cohort_month, l.user_id, month_index
),
-- Step 3: Count total unique users acquired per cohort (M0 baseline)
cohort_sizes AS (
    SELECT 
        cohort_month,
        COUNT(DISTINCT user_id) AS cohort_user_count
    FROM user_first_activity
    GROUP BY cohort_month
)
-- Step 4: Pivot and calculate retention rates
SELECT 
    a.cohort_month,
    s.cohort_user_count AS m0_initial_users,
    COUNT(DISTINCT CASE WHEN a.month_index = 0 THEN a.user_id END) AS m0_active,
    COUNT(DISTINCT CASE WHEN a.month_index = 1 THEN a.user_id END) AS m1_active,
    ROUND(COUNT(DISTINCT CASE WHEN a.month_index = 1 THEN a.user_id END) * 100.0 / s.cohort_user_count, 1) || '%' AS m1_retention_rate,
    COUNT(DISTINCT CASE WHEN a.month_index = 2 THEN a.user_id END) AS m2_active,
    ROUND(COUNT(DISTINCT CASE WHEN a.month_index = 2 THEN a.user_id END) * 100.0 / s.cohort_user_count, 1) || '%' AS m2_retention_rate
FROM user_monthly_activity a
JOIN cohort_sizes s ON a.cohort_month = s.cohort_month
GROUP BY a.cohort_month, s.cohort_user_count
ORDER BY a.cohort_month;
