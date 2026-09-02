-- ==============================================================================
-- Week 05 - Level 4 - 실습 02: 비정규화 와이드 마트 (One Big Table / OBT)
-- ==============================================================================
-- 설명:
--   최신 클라우드 DW(BigQuery, ClickHouse, Snowflake)에서는 조인 비용을 제거하기 위해
--   모든 차원 속성을 팩트 테이블에 펼쳐 담은 OBT(One Big Table)를 구축합니다.

CREATE TABLE IF NOT EXISTS obt_sales_flat_mart (
    order_id VARCHAR(50) PRIMARY KEY,
    order_date DATE,
    customer_id VARCHAR(50),
    customer_name VARCHAR(100),
    customer_city VARCHAR(50),
    customer_tier VARCHAR(20),
    product_id VARCHAR(50),
    product_name VARCHAR(100),
    category_name VARCHAR(50),
    subcategory_name VARCHAR(50),
    quantity INT,
    sales_amount INT
);

INSERT INTO obt_sales_flat_mart VALUES
    ('ORD_1', '2026-08-30', 'C1', 'Alice', 'Seoul', 'VIP', 'P1', 'Noise Cancelling Headphones', 'Electronics', 'Audio', 1, 250000),
    ('ORD_2', '2026-08-30', 'C2', 'Bob', 'Busan', 'GOLD', 'P1', 'Noise Cancelling Headphones', 'Electronics', 'Audio', 2, 500000);

-- JOIN 전혀 없이 단일 테이블 초고속 스캔
SELECT 
    category_name,
    customer_city,
    SUM(quantity) AS total_qty,
    SUM(sales_amount) AS total_revenue
FROM obt_sales_flat_mart
WHERE order_date = '2026-08-30'
GROUP BY category_name, customer_city;
