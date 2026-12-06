select
    order_date,
    country,
    count(*)          as order_count,
    sum(amount_krw)   as revenue_krw
from {{ ref('stg_orders') }}
where status <> 'cancelled'
group by order_date, country
