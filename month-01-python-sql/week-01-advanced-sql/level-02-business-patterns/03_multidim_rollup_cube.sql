-- ==============================================================================
-- Level 2 - Practice 03: Multi-Dimensional Aggregations (GROUP BY ROLLUP & GROUPING)
-- Standard: PostgreSQL 12+ (Compatible with Snowflake, BigQuery, MySQL 8.0+)
-- ==============================================================================
-- 📋 Problem Statement (서술형 실무 시나리오 지문):
--   경영진 보고용 매출 리포트를 생성하기 위해 지역별/카테고리별 상세 매출부터 지역 소계, 전사 총계까지 한 번에 확인할 수 있는 다차원 계층 집계 쿼리를 작성해야 합니다.
--   지역 매출 테이블(`regional_sales`)을 기반으로 `UNION ALL` 연산자 없이 PostgreSQL의 `GROUP BY ROLLUP (region, category)`과 `GROUPING()` 함수만을 활용하여,
--   지역 및 카테고리별 상세 매출('DETAIL'), 지역별 전체 카테고리 소계('SUBTOTAL', 카테고리명 '--- ALL CATEGORIES ---'),
--   전사 전체 총계('TOTAL', 지역명 '=== ALL REGIONS ===', 카테고리명 '=== GRAND TOTAL ===')를 단일 쿼리로 산출하세요.
--   결과는 `region, category, total_sales, agg_level` 컬럼으로 구성하고 상세 내역, 지역별 소계, 전사 총계 순서로 정렬하여 출력하세요.
-- ==============================================================================

-- [PostgreSQL Standard] Multi-Dimensional Hierarchy with ROLLUP & GROUPING
SELECT 
    COALESCE(region, '=== ALL REGIONS ===') AS region,
    COALESCE(category, '--- ALL CATEGORIES ---') AS category,
    SUM(amount) AS total_sales,
    CASE 
        WHEN GROUPING(region) = 1 THEN 'TOTAL'
        WHEN GROUPING(category) = 1 THEN 'SUBTOTAL'
        ELSE 'DETAIL'
    END AS agg_level
FROM regional_sales
GROUP BY ROLLUP (region, category)
ORDER BY GROUPING(region) ASC, region, GROUPING(category) ASC, category;
