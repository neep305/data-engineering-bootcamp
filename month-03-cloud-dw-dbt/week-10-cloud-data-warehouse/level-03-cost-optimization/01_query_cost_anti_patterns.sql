-- ==============================================================================
-- Week 10 - Level 3 - 실습 01: BigQuery 비용 폭탄 안티패턴 (Anti-patterns)
-- 대상 플랫폼: Google BigQuery (Standard SQL)
-- ==============================================================================
-- 설명:
--   BigQuery 온디맨드 요금은 "스캔한 바이트(totalBytesProcessed)"에 비례합니다.
--   아래 안티패턴들은 스캔 바이트를 불필요하게 늘려 비용을 폭증시킵니다.
--   run.py 는 SELECT 문을 Dry Run 으로 실행하여 예상 스캔 바이트를 출력합니다.

-- 실습용 테이블 준비 (파티션 + 클러스터링). run.py 가 default_dataset 을 지정합니다.
CREATE OR REPLACE TABLE large_dw_table (
    event_date   DATE,
    user_id      STRING,
    amount       NUMERIC,
    col_unused_1 STRING,
    col_unused_2 STRING,
    col_unused_3 STRING,
    payload      JSON
)
PARTITION BY event_date
CLUSTER BY user_id;

INSERT INTO large_dw_table
    (event_date, user_id, amount, col_unused_1, col_unused_2, col_unused_3, payload)
VALUES
    (DATE '2026-08-01', 'U1', NUMERIC '50000',  REPEAT('a', 200), REPEAT('b', 200), REPEAT('c', 200), JSON '{"k":"v1"}'),
    (DATE '2026-08-15', 'U2', NUMERIC '80000',  REPEAT('a', 200), REPEAT('b', 200), REPEAT('c', 200), JSON '{"k":"v2"}'),
    (DATE '2026-08-30', 'U1', NUMERIC '120000', REPEAT('a', 200), REPEAT('b', 200), REPEAT('c', 200), JSON '{"k":"v3"}'),
    (DATE '2026-09-05', 'U3', NUMERIC '30000',  REPEAT('a', 200), REPEAT('b', 200), REPEAT('c', 200), JSON '{"k":"v4"}');

-- ❌ 안티패턴 1: SELECT * -> 사용하지 않는 컬럼까지 전부 스캔 (스캔 바이트 최대)
SELECT *
FROM large_dw_table
WHERE event_date = DATE '2026-08-30';

-- ❌ 안티패턴 2: 파티션 컬럼 좌변 가공 -> Partition Pruning 무효화, 전체 파티션 스캔
SELECT user_id, amount
FROM large_dw_table
WHERE FORMAT_DATE('%Y-%m', event_date) = '2026-08';

-- ❌ 안티패턴 3: LIMIT 만 믿고 필터 생략 -> BigQuery 는 스캔 후 잘라내므로 스캔량은 그대로
SELECT *
FROM large_dw_table
LIMIT 5;
