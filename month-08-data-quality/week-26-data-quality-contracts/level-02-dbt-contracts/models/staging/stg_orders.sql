-- Week 26 Level 2: 원천 주문 → 표준화 + 원화(KRW) 환산
-- 환율은 학습용 고정값입니다 (USD=1,400원, JPY=9.3원).
with source as (
    select * from {{ ref('raw_orders') }}
)

select
    order_id,
    customer_id,
    order_ts,
    cast(order_ts as date)                         as order_date,
    upper(trim(currency))                          as currency,
    status,
    country,
    amount,
    round(
        amount * case upper(trim(currency))
                     when 'KRW' then 1.0
                     when 'USD' then 1400.0
                     when 'JPY' then 9.3
                 end
    , 0)                                           as amount_krw
from source

{% if var('inject', 'none') == 'bad_status' %}
-- 🧪 데모 A: 모양(타입)은 계약과 같지만 '내용'이 틀린 행 → 계약은 통과, data test가 잡아야 함
union all
select 'ORD-99999', 'C-999', timestamp '2026-11-01 12:00:00', date '2026-11-01',
       'KRW', 'unknown', 'KR', 1000, 1000
{% elif var('inject', 'none') == 'negative_amount' %}
-- 🧪 데모 B: 음수 금액 → fct_orders 의 check 제약조건(amount > 0)이 DB 레벨에서 INSERT를 거부해야 함
union all
select 'ORD-99998', 'C-998', timestamp '2026-11-01 12:00:00', date '2026-11-01',
       'KRW', 'placed', 'KR', -500, -500
{% endif %}
