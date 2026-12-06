-- ==============================================================================
-- Level 0 - Practice 01: SELECT, WHERE, ORDER BY, LIMIT
-- Standard: PostgreSQL 12+ (Compatible with SQLite, MySQL, Snowflake, BigQuery)
-- ==============================================================================
-- 📋 Problem Statement (서술형 실무 시나리오 지문):
--   온라인 상점에 막 합류한 신입 데이터 엔지니어입니다. 운영팀이 고객, 상품, 주문 테이블에서
--   필요한 행과 컬럼만 골라 보여 달라고 요청했습니다. 아래 7개 요청을 각각 하나의 쿼리로 작성하세요.
--   1) 전체 고객의 customer_id, customer_name, city를 customer_id 오름차순으로 조회
--   2) 서울(Seoul)에 사는 고객의 customer_id, customer_name만 조회
--   3) 가격이 10,000원 이상 100,000원 이하인 상품을 비싼 순으로 조회 (BETWEEN)
--   4) 2026-03-10 이후(당일 포함) 주문 중 상태가 COMPLETED인 주문을 주문일 순으로 조회 (AND)
--   5) 거주 도시 정보가 비어 있는 고객 조회 (IS NULL)
--   6) 이름이 'S'로 시작하는 고객 조회 (LIKE)
--   7) 가장 비싼 상품 상위 3개 조회 (ORDER BY ... LIMIT)
--
-- 💡 SQL 실행 순서 (작성 순서와 다릅니다):
--   FROM → WHERE → SELECT → ORDER BY → LIMIT
-- ==============================================================================

-- 1) SELECT: 필요한 컬럼만 고르고, ORDER BY로 정렬 순서를 명시합니다.
--    ORDER BY가 없으면 결과 순서는 보장되지 않습니다.
SELECT customer_id, customer_name, city
FROM shop_customers
ORDER BY customer_id;

-- 2) WHERE: 조건이 참인 행만 남깁니다. 문자열 값은 작은따옴표로 감쌉니다.
SELECT customer_id, customer_name
FROM shop_customers
WHERE city = 'Seoul'
ORDER BY customer_id;

-- 3) BETWEEN a AND b: 양 끝 값을 포함하는 범위 조건입니다 (price >= 10000 AND price <= 100000).
SELECT product_id, product_name, price
FROM shop_products
WHERE price BETWEEN 10000 AND 100000
ORDER BY price DESC;

-- 4) AND로 여러 조건을 결합합니다. 날짜는 'YYYY-MM-DD' 형식으로 비교합니다.
SELECT order_id, customer_id, order_date, status
FROM shop_orders
WHERE status = 'COMPLETED'
  AND order_date >= '2026-03-10'
ORDER BY order_date, order_id;

-- 5) NULL은 '='로 비교할 수 없습니다. city = NULL은 항상 참이 아니므로 IS NULL을 사용합니다.
SELECT customer_id, customer_name, city
FROM shop_customers
WHERE city IS NULL;

-- 6) LIKE 패턴: '%'는 0개 이상의 임의 문자, '_'는 정확히 1개 문자입니다.
SELECT customer_id, customer_name
FROM shop_customers
WHERE customer_name LIKE 'S%'
ORDER BY customer_id;

-- 7) AS로 컬럼 별칭을 붙이고, LIMIT으로 상위 N개만 가져옵니다.
SELECT product_name AS name, price AS unit_price
FROM shop_products
ORDER BY price DESC
LIMIT 3;
