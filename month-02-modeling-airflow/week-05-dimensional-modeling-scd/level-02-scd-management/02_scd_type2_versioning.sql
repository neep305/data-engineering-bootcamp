-- ==============================================================================
-- Week 05 - Level 2 - 실습 02: SCD Type 2 (새로운 행 추가로 변경 이력 보존)
-- ==============================================================================
-- 설명:
--   고객의 회원 등급이나 주소가 변경되었을 때 이전 행을 마감하고 신규 행을 추가하여
--   모든 과거 변경 이력을 보존합니다.

CREATE TABLE IF NOT EXISTS dim_customer_scd2 (
    customer_sk INTEGER PRIMARY KEY AUTOINCREMENT, -- 대리키
    customer_id VARCHAR(50) NOT NULL,              -- 자연키
    customer_name VARCHAR(100) NOT NULL,
    tier VARCHAR(20) NOT NULL,
    city VARCHAR(50) NOT NULL,
    effective_from DATE NOT NULL,
    effective_to DATE NOT NULL,
    is_current INT NOT NULL                        -- 1: 현재 유효, 0: 과거 이력
);

-- 1. 2026-01-01 초기 가입 (SILVER 등급, 서울 거주)
INSERT INTO dim_customer_scd2 (customer_id, customer_name, tier, city, effective_from, effective_to, is_current) VALUES
    ('CUST_101', 'James Doe', 'SILVER', 'Seoul', '2026-01-01', '9999-12-31', 1);

-- 2. 2026-06-01 등급 승급 발생 (GOLD) -> 1단계: 기존 유효 레코드 마감
UPDATE dim_customer_scd2
SET effective_to = '2026-05-31', is_current = 0
WHERE customer_id = 'CUST_101' AND is_current = 1;

-- 3. 2단계: 신규 레코드 삽입
INSERT INTO dim_customer_scd2 (customer_id, customer_name, tier, city, effective_from, effective_to, is_current) VALUES
    ('CUST_101', 'James Doe', 'GOLD', 'Seoul', '2026-06-01', '9999-12-31', 1);

-- 4. 2026-08-01 이사 발생 (Busan) -> 1단계: 마감
UPDATE dim_customer_scd2
SET effective_to = '2026-07-31', is_current = 0
WHERE customer_id = 'CUST_101' AND is_current = 1;

-- 5. 2단계: 신규 레코드 삽입
INSERT INTO dim_customer_scd2 (customer_id, customer_name, tier, city, effective_from, effective_to, is_current) VALUES
    ('CUST_101', 'James Doe', 'GOLD', 'Busan', '2026-08-01', '9999-12-31', 1);

SELECT customer_sk, customer_id, customer_name, tier, city, effective_from, effective_to, is_current
FROM dim_customer_scd2
ORDER BY customer_id, effective_from;
