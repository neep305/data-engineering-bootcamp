-- ==============================================================================
-- Week 10 - Level 3 - 실습 01: 클라우드 DW 비용 폭탄 안티패턴 (Anti-patterns)
-- ==============================================================================
-- 설명:
--   BigQuery/Snowflake는 스캔한 바이트(Bytes Scanned) 수에 따라 비용이 청구됩니다.

-- ❌ [비용 안티패턴 1] SELECT * 사용 (전체 50개 컬럼을 모두 읽어 비용 10배 발생)
-- SELECT * FROM large_dw_table;

-- ❌ [비용 안티패턴 2] 파티션 컬럼 좌변 가공 (Partition Pruning 무효화)
-- SELECT user_id, amount FROM large_dw_table WHERE strftime('%Y-%m', event_date) = '2026-08';

-- ❌ [비용 안티패턴 3] LIMIT 10을 믿고 필터 생략 (클라우드 DW는 LIMIT이 있어도 전체 파티션을 스캔함)
-- SELECT user_id FROM large_dw_table LIMIT 10;

SELECT '안티패턴 분석 완료: SELECT *, 파티션 좌변 가공, 무의미한 LIMIT은 클라우드 DW 비용을 폭증시킵니다.' AS summary;
