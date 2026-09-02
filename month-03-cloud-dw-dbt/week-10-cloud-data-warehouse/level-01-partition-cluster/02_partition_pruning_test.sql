-- ==============================================================================
-- Week 10 - Level 1 - 실습 02: Partition Pruning & Cluster Filter 실행 계획 검증
-- ==============================================================================

-- [1] 파티션 Pruning 조건 적용 (지정된 일자 블록만 읽음)
EXPLAIN QUERY PLAN
SELECT event_id, user_id, amount
FROM dw_event_logs_partitioned
WHERE event_date = '2026-08-30' AND region = 'KR';

-- [2] 파티션 필터 누락 시 (전체 테이블 스캔 발생 -> 클라우드 비용 폭증)
EXPLAIN QUERY PLAN
SELECT event_id, user_id, amount
FROM dw_event_logs_partitioned
WHERE event_type = 'PURCHASE';
