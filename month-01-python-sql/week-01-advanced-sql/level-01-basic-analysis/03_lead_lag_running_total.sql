-- ==============================================================================
-- Level 1 - Practice 03: Period-over-Period Delta (LEAD/LAG) & Cumulative Running Total
-- Standard: PostgreSQL 12+ (Compatible with Snowflake, BigQuery, MySQL, SQLite)
-- ==============================================================================
-- 📋 Problem Statement (서술형 실무 시나리오 지문):
--   재무 및 매출 분석 팀에서 일별 매출 추이와 누적 성장세를 한눈에 파악할 수 있는 시계열 매출 리포트를 요청했습니다.
--   주문 테이블(`orders`)의 데이터를 바탕으로 일자(`order_date`, 'YYYY-MM-DD')별 총 매출액(`daily_amount`)을 집계하세요.
--   그리고 윈도우 함수 `LAG()`를 활용하여 직전 영업일의 매출액(`prev_day_amount`, 직전 일자 데이터가 없으면 0)을 구한 뒤, 전일 대비 매출 증감액(`diff_from_prev` = 당일 매출 - 전일 매출)을 계산하세요.
--   또한 첫 영업일부터 당일까지의 누적 매출액(`running_total_amount`)을 `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW` 프레임으로 산출하여,
--   `order_date, daily_amount, prev_day_amount, diff_from_prev, running_total_amount` 컬럼을 일자 오름차순(`order_date ASC`)으로 정렬하여 출력하세요.
-- ==============================================================================

WITH daily_sales AS (
    SELECT 
        TO_CHAR(ordered_at, 'YYYY-MM-DD') AS order_date,
        SUM(amount) AS daily_amount
    FROM orders
    GROUP BY TO_CHAR(ordered_at, 'YYYY-MM-DD')
)
SELECT 
    order_date,
    daily_amount,
    COALESCE(LAG(daily_amount, 1) OVER (ORDER BY order_date), 0) AS prev_day_amount,
    daily_amount - COALESCE(LAG(daily_amount, 1) OVER (ORDER BY order_date), daily_amount) AS diff_from_prev,
    SUM(daily_amount) OVER (
        ORDER BY order_date 
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS running_total_amount
FROM daily_sales
ORDER BY order_date;
