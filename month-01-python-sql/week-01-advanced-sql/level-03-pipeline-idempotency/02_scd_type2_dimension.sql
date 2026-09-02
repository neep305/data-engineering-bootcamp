-- ==============================================================================
-- Level 3 - Practice 02: Slowly Changing Dimension Type 2 (SCD Type 2) History Tracking
-- Standard: PostgreSQL 12+ (Compatible with Snowflake, BigQuery, Databricks Delta)
-- ==============================================================================
-- 📋 Problem Statement (서술형 실무 시나리오 지문):
--   고객의 멤버십 등급(`tier`)이나 거주지 주소(`address`)가 변경될 때 기존 데이터를 덮어쓰지 않고 과거 이력을 영구 보존하여 과거 특정 시점의 데이터 감사가 가능하도록 SCD Type 2(Slowly Changing Dimension Type 2) 파이프라인을 구축해야 합니다.
--   새로운 고객 변경분(`staging_user_updates`)이 인입되었을 때, 기존 활성 차원(`dim_user_scd2`, `is_current = 1`)에서 `tier` 또는 `address`가 변경된 대상 레코드의 유효 종료일시를 변경 일자(`end_date = '2026-08-30 00:00:00'`)로 갱신하고 `is_current = 0`으로 만료 처리하세요.
--   이어서 변경된 고객의 새 버전 및 신규 등록 고객을 `is_current = 1`, `start_date = '2026-08-30 00:00:00'`, `end_date = '9999-12-31 23:59:59'`로 신규 삽입한 뒤,
--   전체 감사 이력을 `user_id ASC, start_date ASC` 순으로 조회하여 이력 추적 상태를 검증하세요.
-- ==============================================================================

-- Step 1: Expire existing active records that have updated attributes
UPDATE dim_user_scd2
SET 
    end_date = '2026-08-30 00:00:00',
    is_current = 0
WHERE user_id IN (
    SELECT s.user_id 
    FROM staging_user_updates s
    JOIN dim_user_scd2 d ON s.user_id = d.user_id
    WHERE d.is_current = 1 
      AND (d.tier <> s.tier OR d.address <> s.address)
);

-- Step 2: Insert new active versions (is_current = 1) for updated or newly registered users
INSERT INTO dim_user_scd2 (user_id, user_name, tier, address, start_date, end_date, is_current)
SELECT 
    s.user_id,
    s.user_name,
    s.tier,
    s.address,
    '2026-08-30 00:00:00' AS start_date,
    '9999-12-31 23:59:59' AS end_date,
    1 AS is_current
FROM staging_user_updates s
LEFT JOIN dim_user_scd2 d ON s.user_id = d.user_id AND d.is_current = 1
WHERE d.user_id IS NULL;

-- Step 3: Query the full audit trail
SELECT scd_id, user_id, user_name, tier, address, start_date, end_date, is_current
FROM dim_user_scd2
ORDER BY user_id, start_date;
