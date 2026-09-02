-- models/marts/fct_daily_sales.sql
-- Materialized as TABLE

{{ config(
    materialized='table',
    tags=['finance', 'daily']
) }}

WITH orders AS (
    SELECT * FROM {{ ref('stg_orders') }}
)

SELECT 
    order_date,
    COUNT(order_id) AS total_orders,
    SUM(amount_usd) AS gross_revenue_usd,
    AVG(amount_usd) AS aov_usd
FROM orders
GROUP BY order_date;
