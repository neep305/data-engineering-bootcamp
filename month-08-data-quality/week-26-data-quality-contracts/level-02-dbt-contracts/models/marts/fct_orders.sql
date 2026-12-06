-- 계약(contract)이 걸린 주문 팩트 테이블: 컬럼 이름·타입·제약조건이 _marts.yml과 정확히 일치해야 빌드됩니다.
select
    order_id,
    customer_id,
    order_ts,
    order_date,
    currency,
    status,
    country,
    amount,
    amount_krw
from {{ ref('stg_orders') }}
