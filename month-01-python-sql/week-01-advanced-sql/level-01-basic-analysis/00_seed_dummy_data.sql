-- ==============================================================================
-- 🟢 Level 1: 기본 분석 SQL 실습을 위한 DDL 및 더미 데이터 주입 스크립트
-- 표준 기준: PostgreSQL 12+ (MySQL, SQLite 등 호환)
-- ==============================================================================

-- 1. 유저 마스터 테이블 (users)
DROP TABLE IF EXISTS users CASCADE;
CREATE TABLE users (
    user_id VARCHAR(20) PRIMARY KEY,
    user_name VARCHAR(50) NOT NULL,
    membership_tier VARCHAR(20) NOT NULL
);

INSERT INTO users (user_id, user_name, membership_tier) VALUES 
    ('u_101', 'Alice', 'VIP'),
    ('u_102', 'Bob', 'Gold'),
    ('u_103', 'Charlie', 'Silver');


-- 2. 주문 이력 테이블 (orders)
DROP TABLE IF EXISTS orders CASCADE;
CREATE TABLE orders (
    order_id INT PRIMARY KEY,
    user_id VARCHAR(20) NOT NULL,
    amount INT NOT NULL,
    ordered_at TIMESTAMP NOT NULL
);

INSERT INTO orders (order_id, user_id, amount, ordered_at) VALUES
    (1, 'u_101', 50000, '2026-08-01 10:00:00'),
    (2, 'u_101', 65000, '2026-08-05 14:30:00'),
    (3, 'u_102', 30000, '2026-08-02 11:00:00'),
    (4, 'u_102', 80000, '2026-08-10 09:20:00'),
    (5, 'u_103', 15000, '2026-08-03 16:45:00'),
    (6, 'u_101', 20000, '2026-08-20 18:00:00');


-- 3. 상품 카테고리별 매출 테이블 (products)
DROP TABLE IF EXISTS products CASCADE;
CREATE TABLE products (
    product_id INT PRIMARY KEY,
    category VARCHAR(30) NOT NULL,
    product_name VARCHAR(50) NOT NULL,
    sales_amount INT NOT NULL
);

INSERT INTO products (product_id, category, product_name, sales_amount) VALUES
    (1, 'Electronics', 'Laptop Pro', 1500000),
    (2, 'Electronics', 'Wireless Mouse', 45000),
    (3, 'Electronics', 'Mechanical Keyboard', 150000),
    (4, 'Electronics', 'USB-C Cable', 15000),
    (5, 'Furniture', 'Ergonomic Chair', 350000),
    (6, 'Furniture', 'Standing Desk', 350000),
    (7, 'Furniture', 'Monitor Arm', 85000);
