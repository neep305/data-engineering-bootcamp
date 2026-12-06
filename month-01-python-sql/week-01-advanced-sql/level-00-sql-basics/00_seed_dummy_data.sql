-- ==============================================================================
-- ⚪ Level 0: SQL 기초 선수 과정을 위한 DDL 및 더미 데이터 주입 스크립트
-- 표준 기준: PostgreSQL 12+ (SQLite, MySQL 등에서도 그대로 실행 가능한 ANSI 문법)
-- ==============================================================================

-- 0. 재실행을 위해 기존 실습 테이블 정리 (FK 참조 순서의 역순으로 삭제)
DROP TABLE IF EXISTS shop_orders CASCADE;
DROP TABLE IF EXISTS shop_products CASCADE;
DROP TABLE IF EXISTS shop_customers CASCADE;


-- 1. 고객 마스터 테이블 (shop_customers)
--    city가 NULL이면서 주문이 한 건도 없는 고객(5번 Woojin)이 포함되어 있습니다.

CREATE TABLE shop_customers (
    customer_id     INT PRIMARY KEY,
    customer_name   VARCHAR(50) NOT NULL,
    city            VARCHAR(30),
    membership_tier VARCHAR(20) NOT NULL,
    signup_date     DATE NOT NULL
);

INSERT INTO shop_customers (customer_id, customer_name, city, membership_tier, signup_date) VALUES
    (1, 'Minjun',  'Seoul',   'VIP',    '2026-01-05'),
    (2, 'Seoyeon', 'Busan',   'Gold',   '2026-01-20'),
    (3, 'Jiho',    'Seoul',   'Silver', '2026-02-03'),
    (4, 'Sua',     'Incheon', 'Gold',   '2026-02-14'),
    (5, 'Woojin',  NULL,      'Silver', '2026-03-01');


-- 2. 상품 마스터 테이블 (shop_products)
--    한 번도 주문되지 않은 상품(30번 Notebook)이 포함되어 있습니다.
CREATE TABLE shop_products (
    product_id   INT PRIMARY KEY,
    product_name VARCHAR(50) NOT NULL,
    category     VARCHAR(30) NOT NULL,
    price        INT NOT NULL
);

INSERT INTO shop_products (product_id, product_name, category, price) VALUES
    (10, 'Laptop',       'Electronics', 1200000),
    (11, 'Mouse',        'Electronics', 30000),
    (12, 'Keyboard',     'Electronics', 80000),
    (20, 'Coffee Beans', 'Grocery',     15000),
    (21, 'Green Tea',    'Grocery',     8000),
    (30, 'Notebook',     'Stationery',  3000);


-- 3. 주문 테이블 (shop_orders)
--    주문 1건 = 상품 1종. 상태는 COMPLETED / CANCELLED / PENDING 중 하나입니다.
CREATE TABLE shop_orders (
    order_id    INT PRIMARY KEY,
    customer_id INT NOT NULL REFERENCES shop_customers (customer_id),
    product_id  INT NOT NULL REFERENCES shop_products (product_id),
    quantity    INT NOT NULL,
    order_date  DATE NOT NULL,
    status      VARCHAR(20) NOT NULL
);

INSERT INTO shop_orders (order_id, customer_id, product_id, quantity, order_date, status) VALUES
    (1001, 1, 10, 1, '2026-03-02', 'COMPLETED'),
    (1002, 1, 11, 2, '2026-03-02', 'COMPLETED'),
    (1003, 2, 20, 3, '2026-03-05', 'COMPLETED'),
    (1004, 3, 12, 1, '2026-03-07', 'CANCELLED'),
    (1005, 2, 21, 5, '2026-03-10', 'COMPLETED'),
    (1006, 4, 11, 1, '2026-03-12', 'COMPLETED'),
    (1007, 1, 20, 2, '2026-03-15', 'COMPLETED'),
    (1008, 3, 20, 1, '2026-03-18', 'COMPLETED'),
    (1009, 4, 10, 1, '2026-03-20', 'PENDING');
