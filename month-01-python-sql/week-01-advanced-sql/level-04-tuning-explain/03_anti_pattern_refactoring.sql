-- ==============================================================================
-- Level 4 - Practice 03: SQL Anti-Pattern Refactoring & Short-Circuit Evaluation
-- Standard: PostgreSQL 12+ (Compatible with all SQL RDBMS engines)
-- ==============================================================================
-- 📋 Problem Statement (서술형 실무 시나리오 지문):
--   대규모 트래픽이 발생하는 프로덕션 데이터베이스에서 CPU 및 I/O 병목을 유발하는 대표적인 SQL 안티패턴 2가지를 발견하여 쿼리 리팩토링을 진행해야 합니다.
--   첫 번째로, 인덱스가 걸린 날짜 컬럼을 함수로 감싸 B-Tree 인덱스 탐색을 무력화시키는 비효율 쿼리(`WHERE TO_CHAR(ordered_at, 'YYYY-MM') = '2026-08'`)를
--   B-Tree 인덱스 범위 검색이 가능한 S-argable 조건(`WHERE ordered_at >= '2026-08-01 00:00:00' AND ordered_at < '2026-09-01 00:00:00'`)으로 리팩토링하여 풀 테이블 스캔을 방지하세요.
--   두 번째로, 특정 고객의 주문 존재 여부만을 확인할 목적으로 매칭되는 전체 행을 끝까지 세는 비효율적인 `COUNT(*) > 0` 쿼리를,
--   첫 번째 매칭 레코드를 발견하는 즉시 테이블 스캔을 중단하는 `SELECT EXISTS(SELECT 1 FROM ...)` 단락 평가(Short-Circuit Evaluation) 구조로 리팩토링하여 최적화하세요.
-- ==============================================================================

-- [Anti-Pattern 1] Wrapping Column in Function (Seq Scan)
-- ❌ Bad Query:
EXPLAIN (ANALYZE, BUFFERS)
SELECT COUNT(*) FROM big_orders WHERE TO_CHAR(ordered_at, 'YYYY-MM') = '2026-08';

-- ✅ Refactored Query: S-argable Range Scan
EXPLAIN (ANALYZE, BUFFERS)
SELECT COUNT(*) FROM big_orders 
WHERE ordered_at >= '2026-08-01 00:00:00' AND ordered_at < '2026-09-01 00:00:00';


-- [Anti-Pattern 2] Counting all rows for boolean existence check
-- ❌ Bad Query:
SELECT COUNT(*) > 0 FROM big_orders WHERE user_id = 'user_500';

-- ✅ Refactored Query: Short-circuit evaluation with EXISTS
SELECT EXISTS(SELECT 1 FROM big_orders WHERE user_id = 'user_500');
