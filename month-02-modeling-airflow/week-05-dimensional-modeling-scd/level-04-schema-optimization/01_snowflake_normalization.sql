-- ==============================================================================
-- Week 05 - Level 4 - 실습 01: 스노우플레이크 스키마 (Snowflake Schema - 정규화 모델)
-- ==============================================================================
-- 설명:
--   차원 테이블이 3정규형(3NF)으로 분할되어 저장 공간과 중복은 최소화되지만, 
--   조회 시 많은 JOIN 연산이 발생합니다.

CREATE TABLE IF NOT EXISTS category_dim (
    category_id INT PRIMARY KEY,
    category_name VARCHAR(50)
);

CREATE TABLE IF NOT EXISTS subcategory_dim (
    subcategory_id INT PRIMARY KEY,
    category_id INT,
    subcategory_name VARCHAR(50),
    FOREIGN KEY (category_id) REFERENCES category_dim(category_id)
);

CREATE TABLE IF NOT EXISTS product_snowflake_dim (
    product_id INT PRIMARY KEY,
    subcategory_id INT,
    product_name VARCHAR(100),
    price INT,
    FOREIGN KEY (subcategory_id) REFERENCES subcategory_dim(subcategory_id)
);

INSERT INTO category_dim VALUES (1, 'Electronics');
INSERT INTO subcategory_dim VALUES (101, 1, 'Audio');
INSERT INTO product_snowflake_dim VALUES (1001, 101, 'Noise Cancelling Headphones', 250000);

-- 3단계 다중 조인으로 상품의 카테고리 정보 조회
SELECT p.product_name, s.subcategory_name, c.category_name, p.price
FROM product_snowflake_dim p
JOIN subcategory_dim s ON p.subcategory_id = s.subcategory_id
JOIN category_dim c ON s.category_id = c.category_id;
