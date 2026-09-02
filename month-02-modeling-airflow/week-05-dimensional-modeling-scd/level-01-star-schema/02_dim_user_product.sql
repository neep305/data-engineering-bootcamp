-- ==============================================================================
-- Week 05 - Level 1 - 실습 02: 사용자 차원(Dim User) 및 상품 차원(Dim Product) 모델링
-- ==============================================================================

CREATE TABLE IF NOT EXISTS dim_user (
    user_sk INTEGER PRIMARY KEY AUTOINCREMENT, -- 대리키 (Surrogate Key)
    user_id VARCHAR(50) NOT NULL UNIQUE,       -- 비즈니스 자연키 (Natural Key)
    user_name VARCHAR(100) NOT NULL,
    gender VARCHAR(10),
    age_group VARCHAR(20),
    city VARCHAR(50),
    membership_tier VARCHAR(20) DEFAULT 'BRONZE'
);

INSERT INTO dim_user (user_id, user_name, gender, age_group, city, membership_tier) VALUES
    ('U_1001', 'Alice Kim', 'FEMALE', '20s', 'Seoul', 'VIP'),
    ('U_1002', 'Bob Lee', 'MALE', '30s', 'Busan', 'GOLD'),
    ('U_1003', 'Charlie Park', 'MALE', '40s', 'Incheon', 'SILVER');

CREATE TABLE IF NOT EXISTS dim_product (
    product_sk INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id VARCHAR(50) NOT NULL UNIQUE,
    product_name VARCHAR(100) NOT NULL,
    category_l1 VARCHAR(50) NOT NULL,
    category_l2 VARCHAR(50) NOT NULL,
    brand VARCHAR(50),
    unit_price NUMERIC(12, 2) NOT NULL
);

INSERT INTO dim_product (product_id, product_name, category_l1, category_l2, brand, unit_price) VALUES
    ('P_001', 'Wireless Mouse Pro', 'Electronics', 'Peripherals', 'Logitech', 65000),
    ('P_002', 'Mechanical Keyboard 87', 'Electronics', 'Peripherals', 'Keychron', 145000),
    ('P_003', 'Ergonomic Office Chair', 'Furniture', 'Chairs', 'Sidiz', 320000);

SELECT u.user_name, u.city, p.product_name, p.category_l1, p.unit_price
FROM dim_user u, dim_product p
WHERE u.user_id = 'U_1001' AND p.product_id = 'P_001';
