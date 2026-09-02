-- models/intermediate/int_user_orders.sql
-- Materialized as VIEW

WITH orders AS (
    SELECT * FROM {{ ref('stg_orders') }}
)

SELECT 
    user_id,
    COUNT(order_id) AS total_orders,
    SUM(amount_usd) AS total_spend_usd,
    MIN(order_date) AS first_order_date,
    MAX(order_date) AS latest_order_date
FROM orders
GROUP BY user_id;
