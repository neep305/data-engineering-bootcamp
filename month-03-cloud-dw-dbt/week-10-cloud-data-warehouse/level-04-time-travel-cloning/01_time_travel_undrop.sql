-- ==============================================================================
-- Week 10 - Level 4 - 실습 01: Snowflake Time Travel & UNDROP
-- 대상 플랫폼: Snowflake
-- ==============================================================================
-- 설명:
--   Snowflake Time Travel 은 DATA_RETENTION_TIME_IN_DAYS 기간 동안 과거 시점
--   (AT/BEFORE)의 스냅샷을 조회할 수 있게 합니다. 실수로 UPDATE/DELETE 된
--   데이터를 복원하거나, DROP 된 테이블을 UNDROP 으로 되살릴 수 있습니다.
--   (BigQuery 의 유사 기능은 FOR SYSTEM_TIME AS OF / 스냅샷 테이블입니다.)

-- 1) Time Travel 보존 기간 1일로 테이블 생성
CREATE OR REPLACE TABLE customer_balance (
    cust_id     STRING,
    balance     NUMBER,
    version_tag STRING
) DATA_RETENTION_TIME_IN_DAYS = 1;

INSERT INTO customer_balance VALUES ('C1', 100000, 'ORIGINAL_STATE');

-- 2) 사고 발생: 실수로 모든 잔액을 0으로 덮어씀
UPDATE customer_balance SET balance = 0, version_tag = 'CORRUPTED';

-- 3) Time Travel 복구: 바로 위 UPDATE(직전 쿼리) '이전' 시점의 스냅샷 조회
--    LAST_QUERY_ID() 는 같은 세션의 직전 실행 쿼리(=UPDATE) ID 를 반환합니다.
SELECT 'RECOVERED' AS state, cust_id, balance, version_tag
FROM customer_balance BEFORE(STATEMENT => LAST_QUERY_ID());

-- 4) 현재(사고 후) 상태 확인 - 잔액이 0으로 손상되어 있음
SELECT 'CURRENT' AS state, cust_id, balance, version_tag
FROM customer_balance;

-- 참고) 시점 지정 다른 방법:
--   SELECT * FROM customer_balance AT(OFFSET => -60*5);                 -- 5분 전
--   SELECT * FROM customer_balance AT(TIMESTAMP => '2026-09-04 10:00:00'::TIMESTAMP_LTZ);
--   -- 손상 테이블을 과거 시점으로 완전 복원:
--   CREATE OR REPLACE TABLE customer_balance AS
--       SELECT * FROM customer_balance BEFORE(STATEMENT => '<UPDATE 쿼리ID>');

-- 5) UNDROP: 실수로 DROP 한 테이블을 복구
DROP TABLE customer_balance;
UNDROP TABLE customer_balance;

SELECT 'AFTER_UNDROP' AS state, cust_id, balance, version_tag
FROM customer_balance;
