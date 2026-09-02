-- ==============================================================================
-- Week 05 - Level 4 - 실습 03: 정규화(Snowflake) vs 비정규화(OBT) 실행 계획 및 튜닝
-- ==============================================================================

-- [1] 정규화 스키마의 다중 조인 실행 계획
EXPLAIN QUERY PLAN
SELECT p.product_name, s.subcategory_name, c.category_name, p.price
FROM product_snowflake_dim p
JOIN subcategory_dim s ON p.subcategory_id = s.subcategory_id
JOIN category_dim c ON s.category_id = c.category_id
WHERE c.category_name = 'Electronics';

-- [2] 비정규화 OBT의 단일 테이블 스캔 실행 계획
EXPLAIN QUERY PLAN
SELECT product_name, subcategory_name, category_name, sales_amount
FROM obt_sales_flat_mart
WHERE category_name = 'Electronics';
