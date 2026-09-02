-- tests/assert_total_amount_positive.sql
-- Singular Test: dbt test 규칙상 에러가 발생한 행(Failure rows)을 SELECT함.
-- 반환된 행이 0개여야 테스트 PASS가 됨.

SELECT 
    order_id,
    amount_usd
FROM {{ ref('stg_orders') }}
WHERE amount_usd <= 0;
