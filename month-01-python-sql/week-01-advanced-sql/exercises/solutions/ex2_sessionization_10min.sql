-- Week 01 Exercise 2 정답: 세션 무활동 기준을 30분(1800초) → 10분(600초)으로 변경
-- 결과: 시드 데이터 기준 세션 수 3개 → 4개 (user_B의 10:00 → 10:10 간격이 정확히 600초라 새 세션으로 분할)
-- ==============================================================================
-- Level 2 - Practice 01: Event Sessionization with 30-Minute Inactivity Threshold
-- Standard: PostgreSQL 12+ (Compatible with Snowflake, BigQuery, Spark SQL)
-- ==============================================================================
-- 📋 Problem Statement (서술형 실무 시나리오 지문):
--   웹 로그 분석 시스템을 구축하기 위해 유저의 연속된 클릭스트림 이벤트 로그(`user_web_events`)를 개별 탐색 세션(Session) 단위로 분할하여 지표를 집계해야 합니다.
--   동일 유저의 연속된 두 이벤트 사이의 시간 간격이 30분(1800초) 이상 벌어지거나 유저의 첫 번째 이벤트인 경우 새로운 세션의 시작(`is_new_session = 1`)으로 간주합니다.
--   윈도우 함수 `LAG`와 누적 합계를 활용하여 각 유저별로 고유한 세션 식별자(`session_id`: `user_id || '_S' || 세션번호`)를 부여하고,
--   각 세션별로 `session_id`, `user_id`, 세션 내 발생한 총 이벤트 건수(`event_count`), 세션 시작 시각(`session_start_time`), 세션 종료 시각(`session_end_time`),
--   총 세션 체류 시간(`session_duration_seconds`, 초 단위 반올림)을 집계하여 `session_start_time ASC` 순으로 출력하세요.
-- ==============================================================================

-- Step 1: Calculate the time delta between consecutive user events
WITH event_intervals AS (
    SELECT 
        event_id,
        user_id,
        event_name,
        event_time,
        LAG(event_time) OVER (PARTITION BY user_id ORDER BY event_time) AS prev_event_time
    FROM user_web_events
),
-- Step 2: Flag 1 if gap >= 600 seconds (10 minutes) or if it is the user's first event
session_starts AS (
    SELECT 
        event_id,
        user_id,
        event_name,
        event_time,
        CASE 
            WHEN prev_event_time IS NULL THEN 1
            WHEN EXTRACT(EPOCH FROM (event_time - prev_event_time)) >= 600 THEN 1
            ELSE 0
        END AS is_new_session
    FROM event_intervals
),
-- Step 3: Compute running sum of new session flags to generate unique session_id
sessionized_events AS (
    SELECT 
        event_id,
        user_id,
        event_name,
        event_time,
        user_id || '_S' || SUM(is_new_session) OVER (
            PARTITION BY user_id ORDER BY event_time
        ) AS session_id
    FROM session_starts
)
-- Step 4: Aggregate session duration and event metrics
SELECT 
    session_id,
    user_id,
    COUNT(event_id) AS event_count,
    MIN(event_time) AS session_start_time,
    MAX(event_time) AS session_end_time,
    ROUND(EXTRACT(EPOCH FROM (MAX(event_time) - MIN(event_time)))) AS session_duration_seconds
FROM sessionized_events
GROUP BY session_id, user_id
ORDER BY session_start_time;
