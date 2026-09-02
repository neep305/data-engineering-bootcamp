-- ==============================================================================
-- 🚀 Week 01: 고급 SQL 전체 실습용 통합 더미 데이터 초기화 마스터 스크립트
-- 파일명: 00_init_all_week1_dummy_data.sql
-- 표준 기준: PostgreSQL 12+ (DBeaver, DataGrip, psql 등 완벽 지원)
-- 용도: 단 한 번의 실행으로 Week 01의 Level 1~4 모든 실습 테이블 및 50,000건 더미 데이터를 자동 생성합니다.
-- ==============================================================================

-- ==============================================================================
-- 🟢 [Level 1] 기본 분석 SQL 테이블 (users, orders, products)
-- ==============================================================================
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


-- ==============================================================================
-- 🟡 [Level 2] 실무 비즈니스 패턴 테이블 (user_web_events, user_daily_logins, regional_sales)
-- ==============================================================================
DROP TABLE IF EXISTS user_web_events CASCADE;
CREATE TABLE user_web_events (
    event_id INT PRIMARY KEY,
    user_id VARCHAR(20) NOT NULL,
    event_name VARCHAR(50) NOT NULL,
    event_time TIMESTAMP NOT NULL
);

INSERT INTO user_web_events (event_id, user_id, event_name, event_time) VALUES
    (1, 'user_A', 'page_view', '2026-08-30 09:00:00'),
    (2, 'user_A', 'click_banner', '2026-08-30 09:05:00'),
    (3, 'user_A', 'add_to_cart', '2026-08-30 09:12:00'),
    (4, 'user_A', 'page_view', '2026-08-30 09:47:00'),
    (5, 'user_A', 'purchase', '2026-08-30 09:55:00'),
    (6, 'user_B', 'page_view', '2026-08-30 10:00:00'),
    (7, 'user_B', 'scroll_down', '2026-08-30 10:10:00');

DROP TABLE IF EXISTS user_daily_logins CASCADE;
CREATE TABLE user_daily_logins (
    user_id VARCHAR(20) NOT NULL,
    active_date DATE NOT NULL
);

INSERT INTO user_daily_logins (user_id, active_date) VALUES
    ('u_1', '2026-06-15'), ('u_1', '2026-07-10'), ('u_1', '2026-08-05'),
    ('u_2', '2026-06-20'), ('u_2', '2026-07-22'),
    ('u_3', '2026-06-25'),
    ('u_4', '2026-07-01'), ('u_4', '2026-08-12'),
    ('u_5', '2026-07-15'),
    ('u_6', '2026-08-01');

DROP TABLE IF EXISTS regional_sales CASCADE;
CREATE TABLE regional_sales (
    region VARCHAR(30) NOT NULL,
    category VARCHAR(30) NOT NULL,
    amount INT NOT NULL
);

INSERT INTO regional_sales (region, category, amount) VALUES
    ('Seoul', 'Fashion', 120000),
    ('Seoul', 'Digital', 450000),
    ('Seoul', 'Food', 80000),
    ('Busan', 'Fashion', 90000),
    ('Busan', 'Digital', 210000),
    ('Gyeonggi', 'Food', 150000);


-- ==============================================================================
-- 🟠 [Level 3] 파이프라인 멱등성 & SCD Type 2 테이블
-- ==============================================================================
DROP TABLE IF EXISTS dim_customers CASCADE;
CREATE TABLE dim_customers (
    customer_id VARCHAR(20) PRIMARY KEY,
    customer_name VARCHAR(50) NOT NULL,
    email VARCHAR(100) NOT NULL,
    city VARCHAR(50) NOT NULL,
    updated_at TIMESTAMP NOT NULL
);

INSERT INTO dim_customers (customer_id, customer_name, email, city, updated_at) VALUES
    ('C101', 'Alice', 'alice@oldmail.com', 'Seoul', '2026-08-01 00:00:00'),
    ('C102', 'Bob', 'bob@example.com', 'Busan', '2026-08-01 00:00:00');

DROP TABLE IF EXISTS staging_customers CASCADE;
CREATE TABLE staging_customers (
    customer_id VARCHAR(20) PRIMARY KEY,
    customer_name VARCHAR(50) NOT NULL,
    email VARCHAR(100) NOT NULL,
    city VARCHAR(50) NOT NULL
);

INSERT INTO staging_customers (customer_id, customer_name, email, city) VALUES
    ('C101', 'Alice', 'alice@newcorp.com', 'Seoul'),
    ('C103', 'Charlie', 'charlie@web.com', 'Incheon');

DROP TABLE IF EXISTS dim_user_scd2 CASCADE;
CREATE TABLE dim_user_scd2 (
    scd_id SERIAL PRIMARY KEY,
    user_id VARCHAR(20) NOT NULL,
    user_name VARCHAR(50) NOT NULL,
    tier VARCHAR(20) NOT NULL,
    address VARCHAR(100) NOT NULL,
    start_date TIMESTAMP NOT NULL,
    end_date TIMESTAMP NOT NULL,
    is_current INT NOT NULL
);

INSERT INTO dim_user_scd2 (user_id, user_name, tier, address, start_date, end_date, is_current) VALUES
    ('USR_1', 'Jason', 'SILVER', 'Gangnam-gu, Seoul', '2026-01-01 00:00:00', '9999-12-31 23:59:59', 1),
    ('USR_2', 'Sarah', 'GOLD', 'Haeundae-gu, Busan', '2026-02-01 00:00:00', '9999-12-31 23:59:59', 1);

DROP TABLE IF EXISTS staging_user_updates CASCADE;
CREATE TABLE staging_user_updates (
    user_id VARCHAR(20) PRIMARY KEY,
    user_name VARCHAR(50) NOT NULL,
    tier VARCHAR(20) NOT NULL,
    address VARCHAR(100) NOT NULL
);

INSERT INTO staging_user_updates (user_id, user_name, tier, address) VALUES
    ('USR_1', 'Jason', 'VIP', 'Seocho-gu, Seoul'),
    ('USR_3', 'Michael', 'BRONZE', 'Songdo, Incheon');

DROP TABLE IF EXISTS mart_daily_sales CASCADE;
CREATE TABLE mart_daily_sales (
    batch_date DATE NOT NULL,
    store_id VARCHAR(20) NOT NULL,
    total_orders INT NOT NULL,
    total_amount INT NOT NULL,
    updated_at TIMESTAMP NOT NULL,
    PRIMARY KEY (batch_date, store_id)
);

INSERT INTO mart_daily_sales (batch_date, store_id, total_orders, total_amount, updated_at) VALUES 
    ('2026-08-30', 'STORE_01', 5, 250000, '2026-08-30 08:00:00');

DROP TABLE IF EXISTS staging_daily_sales CASCADE;
CREATE TABLE staging_daily_sales (
    batch_date DATE NOT NULL,
    order_id INT NOT NULL,
    store_id VARCHAR(20) NOT NULL,
    order_amount INT NOT NULL
);

INSERT INTO staging_daily_sales (batch_date, order_id, store_id, order_amount) VALUES
    ('2026-08-30', 101, 'STORE_01', 60000),
    ('2026-08-30', 102, 'STORE_01', 80000),
    ('2026-08-30', 103, 'STORE_02', 150000);


-- ==============================================================================
-- 🔴 [Level 4] 대용량 50,000건 주문 테이블 (big_orders)
-- ==============================================================================
DROP TABLE IF EXISTS big_orders CASCADE;
CREATE TABLE big_orders (
    order_id INTEGER PRIMARY KEY,
    user_id VARCHAR(30) NOT NULL,
    amount INT NOT NULL,
    status VARCHAR(20) NOT NULL,
    ordered_at TIMESTAMP NOT NULL
);

INSERT INTO big_orders (order_id, user_id, amount, status, ordered_at)
SELECT 
    gs AS order_id,
    'user_' || (floor(random() * 2000) + 1)::INT AS user_id,
    (floor(random() * 499) + 1)::INT * 1000 AS amount,
    (ARRAY['COMPLETED', 'PENDING', 'CANCELLED', 'REFUNDED'])[floor(random() * 4 + 1)::INT] AS status,
    TIMESTAMP '2026-08-01 00:00:00' 
      + (floor(random() * 28) || ' days')::INTERVAL 
      + (floor(random() * 24) || ' hours')::INTERVAL AS ordered_at
FROM generate_series(1, 50000) AS gs;
