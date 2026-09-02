-- ==============================================================================
-- Week 05 - Level 2 - 실습 01: SCD Type 1 (단순 덮어쓰기 - 이력 보존 안 함)
-- ==============================================================================
-- 설명:
--   오타 수정이나 현재 상태만 필요할 때 사용하며, 과거 이력을 추적할 수 없습니다.

CREATE TABLE IF NOT EXISTS dim_customer_scd1 (
    customer_id VARCHAR(50) PRIMARY KEY,
    customer_name VARCHAR(100) NOT NULL,
    phone_number VARCHAR(30) NOT NULL,
    address VARCHAR(200) NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 1. 초기 적재
INSERT INTO dim_customer_scd1 (customer_id, customer_name, phone_number, address) VALUES
    ('CUST_101', 'James Doe', '010-1111-2222', 'Gangnam-gu, Seoul');

-- 2. 주소 변경 발생 -> 단순 덮어쓰기 (SCD Type 1)
INSERT INTO dim_customer_scd1 (customer_id, customer_name, phone_number, address, updated_at)
VALUES ('CUST_101', 'James Doe', '010-1111-2222', 'Seocho-gu, Seoul', CURRENT_TIMESTAMP)
ON CONFLICT (customer_id) DO UPDATE SET
    address = excluded.address,
    updated_at = CURRENT_TIMESTAMP;

SELECT customer_id, customer_name, phone_number, address, updated_at 
FROM dim_customer_scd1;
