-- ==============================================================================
-- Level 2 - Practice 04: Funnel Conversion Analysis
-- Standard: PostgreSQL 12+ (Compatible with Snowflake, BigQuery, Spark SQL)
-- ==============================================================================
-- 📋 Problem Statement (서술형 실무 시나리오 지문):
--   마케팅팀에서 웹사이트 유저의 구매 여정을 분석하고자 합니다.
--   클릭스트림 로그(`user_web_events`)를 활용하여 단계별 전환 퍼널(Conversion Funnel)을 구축하고,
--   각 단계에서의 전환율과 이탈률을 산출해야 합니다.
--   퍼널 단계: (1) page_view → (2) click_banner → (3) add_to_cart → (4) purchase
--   각 단계의 고유 유저 수(unique_users), 1단계 대비 전환율(conversion_from_start, %),
--   직전 단계 대비 전환율(conversion_from_prev, %)을 산출하여 step_number ASC 순으로 출력하세요.
-- ==============================================================================

-- Step 1: Define funnel step mapping
WITH funnel_steps AS (
    SELECT 1 AS step_number, 'page_view' AS step_name
    UNION ALL SELECT 2, 'click_banner'
    UNION ALL SELECT 3, 'add_to_cart'
    UNION ALL SELECT 4, 'purchase'
),
-- Step 2: Count unique users per event type
event_user_counts AS (
    SELECT
        f.step_number,
        f.step_name,
        COUNT(DISTINCT e.user_id) AS unique_users
    FROM funnel_steps f
    LEFT JOIN user_web_events e ON f.step_name = e.event_name
    GROUP BY f.step_number, f.step_name
)
-- Step 3: Calculate conversion rates using window functions
SELECT
    step_number,
    step_name,
    unique_users,
    ROUND(unique_users * 100.0 / FIRST_VALUE(unique_users) OVER (ORDER BY step_number), 1) || '%' AS conversion_from_start,
    CASE
        WHEN LAG(unique_users) OVER (ORDER BY step_number) IS NULL THEN '100.0%'
        ELSE ROUND(unique_users * 100.0 / LAG(unique_users) OVER (ORDER BY step_number), 1) || '%'
    END AS conversion_from_prev
FROM event_user_counts
ORDER BY step_number;
