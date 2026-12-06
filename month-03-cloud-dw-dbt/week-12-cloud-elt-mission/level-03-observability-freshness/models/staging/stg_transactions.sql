-- models/staging/stg_transactions.sql
-- 원천 컬럼을 그대로 정형화합니다. schema.yml 의 contract(enforced: true)가
-- 이 모델의 "출력 컬럼 이름·타입"을 빌드 시점에 강제합니다.
SELECT
    txn_id,
    user_id,
    amount,
    currency,
    country,
    txn_timestamp,
    _loaded_at
FROM {{ source('raw', 'transactions') }}
