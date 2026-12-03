-- models/staging/stg_orders.sql
-- Materialized as VIEW

WITH source AS (
    SELECT 
        id AS order_id,
        user_id,
        order_date,
        status,
        amount_cents / 100.0 AS amount_usd
    FROM {{ ref('raw_orders') }}
)

SELECT 
    order_id,
    user_id,
    order_date,
    status,
    amount_usd
FROM source
WHERE status != 'cancelled'
