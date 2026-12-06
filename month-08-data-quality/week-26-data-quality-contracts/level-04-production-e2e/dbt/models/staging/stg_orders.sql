-- 게이트를 통과한 주문 → 원화 환산 (환율은 Level 2와 같은 학습용 고정값)
select
    order_id,
    customer_id,
    cast(order_ts as date)  as order_date,
    currency,
    status,
    country,
    amount,
    round(amount * case currency when 'KRW' then 1.0 when 'USD' then 1400.0 when 'JPY' then 9.3 end, 0) as amount_krw,
    batch_id
from {{ source('dq_gate', 'orders_clean') }}
