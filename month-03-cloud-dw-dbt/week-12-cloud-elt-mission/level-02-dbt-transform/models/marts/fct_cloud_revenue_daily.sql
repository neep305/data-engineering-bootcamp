-- level-02-dbt-transform/models/marts/fct_cloud_revenue_daily.sql
WITH sales AS (
    SELECT * FROM {{ ref('stg_cloud_sales') }}
)

SELECT 
    sale_date,
    country,
    COUNT(txn_id) AS total_transactions,
    ROUND(SUM(amount_usd), 2) AS total_revenue_usd,
    ROUND(AVG(amount_usd), 2) AS avg_ticket_usd
FROM sales
GROUP BY sale_date, country
