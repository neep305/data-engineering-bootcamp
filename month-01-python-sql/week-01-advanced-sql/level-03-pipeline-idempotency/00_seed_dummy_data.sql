-- ==============================================================================
-- 🟠 Level 3: 멱등성 및 SCD Type 2 실습을 위한 DDL 및 더미 데이터 주입 스크립트
-- 표준 기준: PostgreSQL 12+ (SERIAL, ON CONFLICT 문법 지원)
-- ==============================================================================

-- 1. 고객 차원 마스터 및 스테이징 테이블 (UPSERT 실습용)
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
    ('C101', 'Alice', 'alice@newcorp.com', 'Seoul'),   -- 기존 고객 이메일 갱신 대상
    ('C103', 'Charlie', 'charlie@web.com', 'Incheon'); -- 신규 고객 삽입 대상


-- 2. SCD Type 2 유저 이력 및 스테이징 테이블 (SCD Type 2 실습용)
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
    ('USR_1', 'Jason', 'VIP', 'Seocho-gu, Seoul'),     -- 등급 및 주소 변경 발생
    ('USR_3', 'Michael', 'BRONZE', 'Songdo, Incheon'); -- 신규 가입


-- 3. 일별 매장 매출 마트 및 스테이징 테이블 (원자적 파티션 교체 실습용)
DROP TABLE IF EXISTS mart_daily_sales CASCADE;
CREATE TABLE mart_daily_sales (
    batch_date DATE NOT NULL,
    store_id VARCHAR(20) NOT NULL,
    total_orders INT NOT NULL,
    total_amount INT NOT NULL,
    updated_at TIMESTAMP NOT NULL,
    PRIMARY KEY (batch_date, store_id)
);

-- 과거 구버전 데이터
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
