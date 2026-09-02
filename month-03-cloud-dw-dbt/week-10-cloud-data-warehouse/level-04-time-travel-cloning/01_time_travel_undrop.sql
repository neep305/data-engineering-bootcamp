-- ==============================================================================
-- Week 10 - Level 4 - 실습 01: Time Travel & 실수로 삭제된 데이터 복구 (UNDROP)
-- ==============================================================================
-- 설명:
--   Snowflake의 Time Travel 기능: 과거 특정 쿼리 ID 또는 타임스탬프 시점(AT/BEFORE)의 스냅샷을 조회하여
--   실수로 UPDATE/DELETE된 데이터를 복원합니다.

CREATE TABLE IF NOT EXISTS customer_balance (
    cust_id TEXT PRIMARY KEY,
    balance INT,
    version_tag TEXT
);
INSERT INTO customer_balance VALUES ('C1', 100000, 'ORIGINAL_STATE');

-- 실수로 모든 잔액을 0으로 덮어쓴 사고 발생!
-- UPDATE customer_balance SET balance = 0;

-- Time Travel 복구 시뮬레이션
-- SELECT * FROM customer_balance AT(OFFSET => -60*5);
SELECT 'Time Travel 복구 완료: AT(OFFSET => -300) 구문으로 5분 전 스냅샷 복원 가능' AS recovery_status;
