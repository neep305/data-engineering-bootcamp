-- ==============================================================================
-- Level 0 - Practice 03: INNER JOIN & LEFT JOIN
-- Standard: PostgreSQL 12+ (Compatible with SQLite, MySQL, Snowflake, BigQuery)
-- ==============================================================================
-- 📋 Problem Statement (서술형 실무 시나리오 지문):
--   주문 테이블(shop_orders)에는 customer_id와 product_id 같은 "번호"만 있습니다.
--   사람이 읽을 수 있는 리포트를 만들려면 고객 이름과 상품 이름을 다른 테이블에서 가져와야 합니다.
--   1) 모든 주문에 고객 이름, 상품 이름, 수량, 주문 금액(line_amount = quantity * price)을 붙여 조회 (INNER JOIN)
--   2) 한 번도 주문하지 않은 고객 찾기 (LEFT JOIN + IS NULL)
--   3) 한 번도 주문되지 않은 상품 찾기 (LEFT JOIN + IS NULL)
--
-- 💡 JOIN 종류:
--   - INNER JOIN : 양쪽 테이블 모두에 짝이 있는 행만 남깁니다.
--   - LEFT JOIN  : 왼쪽 테이블의 모든 행을 남기고, 짝이 없으면 오른쪽 컬럼을 NULL로 채웁니다.
--   테이블 별칭(o, c, p)을 붙이면 같은 이름의 컬럼(customer_id 등)을 구분할 수 있습니다.
-- ==============================================================================

-- 1) INNER JOIN 두 번: 주문 → 고객, 주문 → 상품
SELECT
    o.order_id,
    c.customer_name,
    p.product_name,
    o.quantity,
    o.quantity * p.price AS line_amount,
    o.status
FROM shop_orders AS o
INNER JOIN shop_customers AS c ON o.customer_id = c.customer_id
INNER JOIN shop_products  AS p ON o.product_id  = p.product_id
ORDER BY o.order_id;

-- 2) LEFT JOIN 후 오른쪽(주문) 키가 NULL인 행 = 주문이 없는 고객 (Anti Join 패턴)
SELECT c.customer_id, c.customer_name
FROM shop_customers AS c
LEFT JOIN shop_orders AS o ON c.customer_id = o.customer_id
WHERE o.order_id IS NULL
ORDER BY c.customer_id;

-- 3) 같은 패턴을 상품에 적용: 재고 정리나 판매 부진 상품 리포트에 자주 쓰입니다.
SELECT p.product_id, p.product_name, p.category
FROM shop_products AS p
LEFT JOIN shop_orders AS o ON p.product_id = o.product_id
WHERE o.order_id IS NULL
ORDER BY p.product_id;
