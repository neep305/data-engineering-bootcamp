-- ==============================================================================
-- Week 10 - Level 1 - 실습 02: Partition Pruning 스캔 바이트 비교 (BigQuery Dry Run)
-- 대상 플랫폼: Google BigQuery (Standard SQL)
-- ==============================================================================
-- 설명:
--   BigQuery 에는 EXPLAIN QUERY PLAN 이 없습니다. 대신 Dry Run 으로 "실제 스캔 예상
--   바이트(totalBytesProcessed)"를 미리 확인할 수 있습니다. run.py 는 아래 두 쿼리를
--   Dry Run 으로 실행하여 파티션 필터 유무에 따른 스캔량 차이를 보여줍니다.
--   Dry Run 은 데이터를 읽지 않으므로 과금되지 않습니다.

-- [1] 파티션 Pruning 적용: event_date 로 특정 파티션만 스캔 (권장)
SELECT event_id, user_id, amount
FROM dw_event_logs_partitioned
WHERE event_date = DATE '2026-08-30'
  AND region = 'KR';

-- [2] 파티션 필터 누락: 모든 날짜 파티션을 스캔 -> 스캔 바이트/비용 급증
--     (event_type 은 파티션/클러스터 키가 아니므로 Pruning 이 동작하지 않습니다.)
SELECT event_id, user_id, amount
FROM dw_event_logs_partitioned
WHERE event_type = 'PURCHASE';
