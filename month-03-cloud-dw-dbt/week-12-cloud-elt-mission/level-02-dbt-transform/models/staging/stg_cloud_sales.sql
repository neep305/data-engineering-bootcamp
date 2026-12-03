-- level-02-dbt-transform/models/staging/stg_cloud_sales.sql
WITH source AS (
    SELECT * FROM {{ ref('stg_raw_transactions') }}
)

SELECT 
    txn_id,
    user_id,
    country,
    CASE 
        WHEN currency = 'KRW' THEN amount / 1350.0
        ELSE amount
    END AS amount_usd,
    DATE(txn_timestamp) AS sale_date
FROM source
