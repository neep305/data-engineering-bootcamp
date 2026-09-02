-- ==============================================================================
-- Level 4 - Practice 01: Query Execution Plan (EXPLAIN ANALYZE) & Index Scan vs Seq Scan
-- Standard: PostgreSQL 12+ (Compatible with MySQL 8.0+, Snowflake, SQLite)
-- ==============================================================================
-- 📋 Problem Statement (서술형 실무 시나리오 지문):
--   50,000건의 주문 데이터가 적재된 대용량 테이블 `big_orders`에서 특정 사용자(`user_id = 'user_999'`)의 주문 내역을 조회하는 쿼리가 서비스 응답 지연을 유발하고 있습니다.
--   `EXPLAIN (ANALYZE, BUFFERS)` 명령어를 사용하여 인덱스가 없는 상태에서의 실행 계획을 분석하고, 전체 테이블을 풀 스캔하는 `Seq Scan` 방식과 높은 버퍼 블록 I/O 비용을 확인하세요.
--   이후 `user_id` 컬럼에 B-Tree 인덱스 `idx_big_orders_user_id`를 생성한 뒤, 동일한 조회 쿼리의 실행 계획을 재분석하여 `Index Scan` 또는 `Bitmap Index Scan`으로의 경로 전환과
--   실행 시간 및 버퍼 I/O의 획기적인 절감 효과를 검증하세요.
-- ==============================================================================

-- [1] Unindexed execution plan (Full Table / Seq Scan)
EXPLAIN (ANALYZE, BUFFERS)
SELECT order_id, user_id, amount, status
FROM big_orders
WHERE user_id = 'user_999';

-- [2] Create B-Tree Index
CREATE INDEX IF NOT EXISTS idx_big_orders_user_id ON big_orders(user_id);

-- [3] Indexed execution plan (Index Scan / SEARCH TABLE)
EXPLAIN (ANALYZE, BUFFERS)
SELECT order_id, user_id, amount, status
FROM big_orders
WHERE user_id = 'user_999';
