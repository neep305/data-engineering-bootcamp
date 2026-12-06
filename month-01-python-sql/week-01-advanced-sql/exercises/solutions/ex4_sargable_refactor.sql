-- Week 01 Exercise 4 정답: 안티패턴 vs 리팩토링 실행 계획 비교
-- PostgreSQL 에서는 EXPLAIN (ANALYZE, BUFFERS) 로 실제 실행 시간(ms)과 buffer hit 수를 비교합니다.
-- 채점기는 SQLite EXPLAIN QUERY PLAN 으로 Full SCAN vs Index SEARCH 여부만 확인합니다.

-- ❌ 안티패턴: 컬럼을 함수로 감싸 인덱스를 무력화 (Seq Scan)
EXPLAIN (ANALYZE, BUFFERS)
SELECT COUNT(*) FROM big_orders WHERE TO_CHAR(ordered_at, 'YYYY-MM') = '2026-08';

-- ✅ 리팩토링: 원본 컬럼에 대한 반열린 구간 범위 조건 (Index Range Scan)
EXPLAIN (ANALYZE, BUFFERS)
SELECT COUNT(*) FROM big_orders
WHERE ordered_at >= '2026-08-01 00:00:00' AND ordered_at < '2026-09-01 00:00:00';

-- ✅ 존재 여부는 COUNT(*) 대신 EXISTS 단락 평가
SELECT EXISTS(SELECT 1 FROM big_orders WHERE user_id = 'user_500');
