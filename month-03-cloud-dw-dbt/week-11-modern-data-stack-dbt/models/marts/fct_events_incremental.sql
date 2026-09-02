-- models/marts/fct_events_incremental.sql
-- Materialized as INCREMENTAL TABLE

{{ config(
    materialized='incremental',
    unique_key='event_id',
    incremental_strategy='merge',
    on_schema_change='append_new_columns'
) }}

WITH raw_events AS (
    SELECT 
        event_id,
        user_id,
        event_time,
        event_name,
        payload_json
    FROM {{ source('raw_data', 'events') }}

    {% if is_incremental() %}
        -- 증분 실행 시: 이미 적재된 최대 타임스탬프 이후의 데이터만 필터링
        WHERE event_time > (SELECT MAX(event_time) FROM {{ this }})
    {% endif %}
)

SELECT * FROM raw_events;
