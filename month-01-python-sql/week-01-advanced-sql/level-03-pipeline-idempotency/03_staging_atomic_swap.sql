-- ==============================================================================
-- Level 3 - Practice 03: Pre-Ingestion Data Quality Audit & Atomic Partition Swap
-- Standard: PostgreSQL 12+ (Compatible with all ANSI SQL DWs)
-- ==============================================================================
-- 📋 Problem Statement (서술형 실무 시나리오 지문):
--   프로덕션 데이터 마트의 신뢰성을 보장하기 위해, 원천 배치 데이터를 마트에 직접 쓰지 않고 데이터 품질(DQ) 감사와 트랜잭션 원자적 파티션 교체(Atomic Partition Swap)를 수행하는 적재 파이프라인을 구현해야 합니다.
--   먼저 일별 스테이징 테이블(`staging_daily_sales`)에서 '2026-08-30' 배치 데이터의 총 건수와 매출 총액을 확인하고, 결측치나 0 이하의 비정상 주문 금액(`order_amount IS NULL OR order_amount <= 0`)이 0건인지 사전에 검증하세요.
--   품질 검증이 통과되면 프로덕션 마트(`mart_daily_sales`)에서 해당 일자(`batch_date = '2026-08-30'`)의 기존 파티션을 삭제(`DELETE`)한 후,
--   스테이징 데이터를 매장(`store_id`)별로 집계하여 원자적으로 삽입(`INSERT`)하고 최종 마트 데이터를 `batch_date, store_id ASC` 순으로 조회하여 결과를 확인하세요.
-- ==============================================================================

-- [1] Data Quality Pre-Ingestion Audit
SELECT 
    COUNT(*) AS staging_count,
    SUM(order_amount) AS staging_total_amount,
    COUNT(CASE WHEN order_amount IS NULL OR order_amount <= 0 THEN 1 END) AS invalid_rows
FROM staging_daily_sales
WHERE batch_date = '2026-08-30';

-- [2] Idempotent Partition Replacement
DELETE FROM mart_daily_sales 
WHERE batch_date = '2026-08-30';

INSERT INTO mart_daily_sales (batch_date, store_id, total_orders, total_amount, updated_at)
SELECT 
    batch_date,
    store_id,
    COUNT(order_id) AS total_orders,
    SUM(order_amount) AS total_amount,
    CURRENT_TIMESTAMP
FROM staging_daily_sales
WHERE batch_date = '2026-08-30'
GROUP BY batch_date, store_id;

-- [3] Query production mart
SELECT batch_date, store_id, total_orders, total_amount, updated_at
FROM mart_daily_sales
ORDER BY batch_date, store_id;
