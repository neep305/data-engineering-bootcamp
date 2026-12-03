-- 스테이징 모델: 원천 결제 데이터를 정제하여 분석용 팩트 테이블로 변환
-- CI 파이프라인의 sqlfluff lint 단계가 이 파일을 실제로 검사합니다.
select
    user_id,
    order_date,
    sum(amount) as total_amount,
    count(*) as order_count
from raw_sales
where amount > 0
group by
    user_id,
    order_date
