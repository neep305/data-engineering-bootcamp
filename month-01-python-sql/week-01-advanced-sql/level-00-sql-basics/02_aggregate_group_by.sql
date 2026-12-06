-- ==============================================================================
-- Level 0 - Practice 02: Aggregate Functions, GROUP BY, HAVING
-- Standard: PostgreSQL 12+ (Compatible with SQLite, MySQL, Snowflake, BigQuery)
-- ==============================================================================
-- 📋 Problem Statement (서술형 실무 시나리오 지문):
--   운영팀이 주간 회의 자료에 넣을 요약 숫자를 요청했습니다. 행 하나하나가 아니라
--   "몇 건인지, 합계가 얼마인지"를 그룹별로 계산해야 합니다.
--   1) 전체 주문 건수(total_orders)와 한 번이라도 주문한 고객 수(ordering_customers)
--   2) 주문 상태(status)별 주문 건수(order_count)를 status 오름차순으로 조회
--   3) COMPLETED 주문만 대상으로 고객별 주문 건수(completed_orders)와 총 수량(total_quantity) 집계
--   4) 상품이 2개 이상인 카테고리만 골라 상품 수, 최저가, 최고가, 평균가(정수 반올림) 조회 (HAVING)
--
-- 💡 WHERE vs HAVING:
--   - WHERE  : 그룹을 만들기 "전" 개별 행을 거릅니다. (집계 함수 사용 불가)
--   - HAVING : 그룹을 만든 "후" 집계 결과를 거릅니다. (COUNT(*) >= 2 등)
--   실행 순서: FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY
-- ==============================================================================

-- 1) 집계 함수는 여러 행을 하나의 값으로 요약합니다.
--    COUNT(*)는 행 수, COUNT(DISTINCT col)은 중복을 제거한 값의 개수입니다.
SELECT
    COUNT(*)                    AS total_orders,
    COUNT(DISTINCT customer_id) AS ordering_customers
FROM shop_orders;

-- 2) GROUP BY: 같은 status 값을 가진 행끼리 묶어 그룹마다 한 행을 만듭니다.
SELECT status, COUNT(*) AS order_count
FROM shop_orders
GROUP BY status
ORDER BY status;

-- 3) WHERE로 COMPLETED 행만 남긴 뒤 고객별로 묶습니다.
--    SELECT에는 GROUP BY 컬럼 또는 집계 함수만 올 수 있습니다.
SELECT
    customer_id,
    COUNT(*)      AS completed_orders,
    SUM(quantity) AS total_quantity
FROM shop_orders
WHERE status = 'COMPLETED'
GROUP BY customer_id
ORDER BY customer_id;

-- 4) HAVING: 그룹 단위 조건. 상품이 1개뿐인 Stationery 카테고리는 제외됩니다.
SELECT
    category,
    COUNT(*)          AS product_count,
    MIN(price)        AS min_price,
    MAX(price)        AS max_price,
    ROUND(AVG(price)) AS avg_price
FROM shop_products
GROUP BY category
HAVING COUNT(*) >= 2
ORDER BY category;
