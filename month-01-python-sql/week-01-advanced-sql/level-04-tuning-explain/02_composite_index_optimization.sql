-- ==============================================================================
-- Level 4 - Practice 02: Composite Index Column Order & Covering Index (Index Only Scan)
-- Standard: PostgreSQL 12+ (Compatible with Snowflake, BigQuery, MySQL 8.0+)
-- ==============================================================================
-- 📋 Problem Statement (서술형 실무 시나리오 지문):
--   주문 완료 상태와 특정 일자 이후의 주문을 빈번하게 조회하는 다중 조건 검색 쿼리(`WHERE status = 'COMPLETED' AND ordered_at >= '2026-08-15 00:00:00'`)의 성능을 극대화하기 위한 인덱스 설계 전략을 수립해야 합니다.
--   인덱스 컬럼 순서 규칙에 따라 등치(`=`) 비교 컬럼을 선두에 배치한 `(status, ordered_at)` 결합 인덱스(`idx_orders_status_date`)를 생성하고 `EXPLAIN (ANALYZE, BUFFERS)`를 통해 인덱스 레인지 스캔 효율성을 분석하세요.
--   이어서 조회 대상 컬럼(`amount`)을 인덱스 리프 노드에 부가 데이터로 포함하는 커버링 인덱스(`idx_orders_covering ... INCLUDE (amount)`)를 생성하여,
--   실제 테이블 본문(Heap Page) 접근을 100% 제거하는 `Index Only Scan`을 유도하고 Heap Fetches I/O가 완전히 제거됨을 입증하세요.
-- ==============================================================================

-- [1] Create Composite Index (Equality predicate column placed leading)
CREATE INDEX IF NOT EXISTS idx_orders_status_date ON big_orders(status, ordered_at);

-- [2] Analyze query execution with composite index
EXPLAIN (ANALYZE, BUFFERS)
SELECT order_id, user_id, amount
FROM big_orders
WHERE status = 'COMPLETED' AND ordered_at >= '2026-08-15 00:00:00';

-- [3] Create Covering Index (Index Only Scan)
CREATE INDEX IF NOT EXISTS idx_orders_covering ON big_orders(status, ordered_at) INCLUDE (amount);

EXPLAIN (ANALYZE, BUFFERS)
SELECT status, ordered_at, amount
FROM big_orders
WHERE status = 'COMPLETED' AND ordered_at >= '2026-08-15 00:00:00';
