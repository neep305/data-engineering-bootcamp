-- ==============================================================================
-- Level 0 - Practice 04: JOIN + GROUP BY 미니 리포트 (Level 0 종합 미션)
-- Standard: PostgreSQL 12+ (Compatible with SQLite, MySQL, Snowflake, BigQuery)
-- ==============================================================================
-- 📋 Problem Statement (서술형 실무 시나리오 지문):
--   3월 매출 회의에서 "누가, 무엇을, 어디서 많이 샀는지"를 보여 줄 리포트가 필요합니다.
--   매출은 COMPLETED 주문만 인정합니다. 매출액은 quantity * price 입니다.
--   1) 고객별 리포트: 주문이 없는 고객도 0원으로 포함하여 customer_id, customer_name,
--      membership_tier, completed_orders, revenue를 매출 높은 순(동률이면 customer_id 순)으로 조회
--   2) 카테고리별 리포트: category, order_count, total_quantity, revenue를 매출 높은 순으로 조회
--   3) 도시별 리포트: 매출이 50,000원 이상인 도시만 city, customer_count, revenue를 매출 높은 순으로 조회
--
-- 💡 LEFT JOIN에서 조건을 어디에 둘까?
--   - ON 절의 o.status = 'COMPLETED'  → 고객 행은 모두 남고, 짝이 없으면 NULL (주문 없는 고객도 0원으로 표시)
--   - WHERE 절의 o.status = 'COMPLETED' → NULL 행이 걸러져 결국 INNER JOIN처럼 동작 (Woojin이 사라짐)
-- ==============================================================================

-- 1) 고객별 매출: LEFT JOIN의 ON 절에 상태 조건을 두고, COALESCE로 NULL 합계를 0으로 바꿉니다.
--    COUNT(o.order_id)는 NULL을 세지 않으므로 주문 없는 고객은 0이 됩니다.
SELECT
    c.customer_id,
    c.customer_name,
    c.membership_tier,
    COUNT(o.order_id)                   AS completed_orders,
    COALESCE(SUM(o.quantity * p.price), 0) AS revenue
FROM shop_customers AS c
LEFT JOIN shop_orders AS o
       ON c.customer_id = o.customer_id
      AND o.status = 'COMPLETED'
LEFT JOIN shop_products AS p ON o.product_id = p.product_id
GROUP BY c.customer_id, c.customer_name, c.membership_tier
ORDER BY revenue DESC, c.customer_id;

-- 2) 카테고리별 매출: INNER JOIN 후 WHERE로 COMPLETED만 남기고 카테고리로 묶습니다.
SELECT
    p.category,
    COUNT(*)                 AS order_count,
    SUM(o.quantity)          AS total_quantity,
    SUM(o.quantity * p.price) AS revenue
FROM shop_orders AS o
INNER JOIN shop_products AS p ON o.product_id = p.product_id
WHERE o.status = 'COMPLETED'
GROUP BY p.category
ORDER BY revenue DESC;

-- 3) 도시별 매출: 테이블 3개 JOIN + GROUP BY + HAVING
--    customer_count는 같은 고객의 여러 주문을 한 번만 세도록 COUNT(DISTINCT ...)를 사용합니다.
SELECT
    c.city,
    COUNT(DISTINCT c.customer_id) AS customer_count,
    SUM(o.quantity * p.price)     AS revenue
FROM shop_orders AS o
INNER JOIN shop_customers AS c ON o.customer_id = c.customer_id
INNER JOIN shop_products  AS p ON o.product_id  = p.product_id
WHERE o.status = 'COMPLETED'
GROUP BY c.city
HAVING SUM(o.quantity * p.price) >= 50000
ORDER BY revenue DESC;
