-- ==============================================================================
-- Level 1 - Practice 02: Window Ranking Functions & Deterministic Deduplication
-- Standard: PostgreSQL 12+ (Compatible with Snowflake, BigQuery, MySQL, SQLite)
-- ==============================================================================
-- 📋 Problem Statement (서술형 실무 시나리오 지문):
--   상품 카테고리별 매출 분석 및 데이터 수집 파이프라인의 중복 제거를 위해 다음 두 가지 비즈니스 요구사항을 해결하는 쿼리를 작성하세요:
--
--   1. 상품 테이블(`products`)에서 각 카테고리(`category`) 내 개별 상품(`product_name`)들의 매출액(`sales_amount`) 순위를 비교 분석하고자 합니다.
--      동일 카테고리 내에서 매출액이 높은 순으로 `ROW_NUMBER() AS row_num`, `RANK() AS rnk`, `DENSE_RANK() AS dense_rnk`를 각각 계산하여
--      `category, product_name, sales_amount, row_num, rnk, dense_rnk`를 출력하고 `category ASC, sales_amount DESC` 순으로 정렬하여 동점자 처리 방식의 차이를 확인하세요.
--
--   2. 데이터 수집 파이프라인에서 동일 유저의 주문 이벤트가 누적 적재될 때 최신 상태만을 추출해야 합니다.
--      주문 테이블(`orders`)에서 각 사용자(`user_id`)별로 주문 일시(`ordered_at`)가 가장 최신인 주문 1건만을 `ROW_NUMBER() = 1` 윈도우 함수를 사용하여 추출하고,
--      `order_id, user_id, amount, ordered_at`을 `user_id ASC` 순으로 출력하세요.
-- ==============================================================================

-- [Query 1] Compare ROW_NUMBER(), RANK(), and DENSE_RANK()
SELECT 
    category,
    product_name,
    sales_amount,
    ROW_NUMBER() OVER (PARTITION BY category ORDER BY sales_amount DESC) AS row_num,
    RANK() OVER (PARTITION BY category ORDER BY sales_amount DESC) AS rnk,
    DENSE_RANK() OVER (PARTITION BY category ORDER BY sales_amount DESC) AS dense_rnk
FROM products
ORDER BY category, sales_amount DESC;

-- [Query 2] Deterministic Deduplication: Extract latest 1 order per user
WITH ranked_orders AS (
    SELECT 
        order_id,
        user_id,
        amount,
        ordered_at,
        ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY ordered_at DESC) AS ranking
    FROM orders
)
SELECT 
    order_id,
    user_id,
    amount,
    ordered_at
FROM ranked_orders
WHERE ranking = 1
ORDER BY user_id;
