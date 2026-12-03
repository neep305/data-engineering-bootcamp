-- ==============================================================================
-- Week 10 - 실습 02: 비용 최적화 쿼리 (Cost Optimized Query)
-- 대상 플랫폼: Google BigQuery (Standard SQL)
-- ==============================================================================
-- 설명:
--   실습 01 에서 만든 large_dw_table 을 최적으로 조회합니다.
--   run.py 가 이 SELECT 를 Dry Run 으로 실행하므로, 실습 01 의 SELECT * 대비
--   스캔 예상 바이트가 얼마나 줄어드는지 직접 비교할 수 있습니다.

-- ✅ 최적화 원칙:
--   1) 필요한 컬럼만 지정 (SELECT user_id, amount) -> 사용하지 않는 컬럼 스캔 제거
--   2) 파티션 컬럼(event_date)에 가공 없이 범위 조건 -> Partition Pruning 활성화
SELECT
    user_id,
    SUM(amount) AS total_amount
FROM large_dw_table
WHERE event_date >= DATE '2026-08-01'
  AND event_date <  DATE '2026-09-01'
GROUP BY user_id
ORDER BY total_amount DESC;
