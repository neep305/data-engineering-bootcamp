-- 국가별 일일 매출 (취소 제외). 소비자(BI 대시보드)가 의존하는 '공개 인터페이스' 모델입니다.
select
    order_date,
    country,
    count(*)                         as order_count,
{% if var('break_contract', false) %}
    -- 🧪 데모용: 누군가 실수로 타입을 문자열로 바꿨다! → 계약 위반으로 빌드 자체가 실패해야 함
    cast(sum(amount_krw) as varchar) as revenue_krw
{% else %}
    sum(amount_krw)                  as revenue_krw
{% endif %}
from {{ ref('fct_orders') }}
where status <> 'cancelled'
group by order_date, country
