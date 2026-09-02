-- ==============================================================================
-- Level 1 - Practice 01: Multi-Step Data Aggregation and Modularization using CTE
-- Standard: PostgreSQL 12+ (Compatible with Snowflake, BigQuery, MySQL, SQLite)
-- ==============================================================================
-- 📋 Problem Statement (서술형 실무 시나리오 지문):
--   당신은 이커머스 플랫폼의 데이터 엔지니어입니다. 마케팅 및 CRM 부서에서 매월 높은 금액을 결제하는 우수 고객을 분석하기 위해 월별 고객 주문 요약 데이터를 요청했습니다.
--   주문 이력 테이블(`orders`)을 기반으로 각 사용자(`user_id`)의 월별(`ordered_at` 기준 'YYYY-MM') 총 주문 건수(`total_orders`), 총 주문 금액(`total_amount`), 평균 주문 금액(`avg_amount`, 소수점 둘째 자리 반올림)을 집계하세요.
--   이 중 해당 월의 총 주문 금액이 100,000원 이상인 고액 구매 고객만을 선별한 뒤, 사용자 마스터 테이블(`users`)과 조인하여 `order_month`, `user_id`, `user_name`, `membership_tier`, `total_orders`, `total_amount`, `avg_amount` 컬럼을 출력하는 SQL 쿼리를 CTE(Common Table Expression)를 활용한 모듈식 파이프라인 구조로 작성하세요.
--   결과는 최신 월(`order_month DESC`), 총 주문 금액이 높은 순(`total_amount DESC`)으로 정렬되어야 합니다.
--
-- 💡 DBMS Date Format Compatibility:
--   - PostgreSQL: TO_CHAR(ordered_at, 'YYYY-MM')
--   - MySQL: DATE_FORMAT(ordered_at, '%Y-%m')
--   - Snowflake: TO_VARCHAR(ordered_at, 'YYYY-MM')
--   - SQLite: strftime('%Y-%m', ordered_at)
-- ==============================================================================

-- Step 1: Calculate monthly user order metrics
WITH user_monthly_orders AS (
    SELECT 
        user_id,
        TO_CHAR(ordered_at, 'YYYY-MM') AS order_month,
        COUNT(order_id) AS total_orders,
        SUM(amount) AS total_amount,
        AVG(amount) AS avg_amount
    FROM orders
    GROUP BY user_id, TO_CHAR(ordered_at, 'YYYY-MM')
),
-- Step 2: Filter high-spending users (monthly spend >= 100,000)
high_spending_users AS (
    SELECT 
        user_id,
        order_month,
        total_orders,
        total_amount,
        ROUND(avg_amount, 2) AS avg_amount
    FROM user_monthly_orders
    WHERE total_amount >= 100000
)
-- Step 3: Final Output joining user profile metadata
SELECT 
    h.order_month,
    h.user_id,
    u.user_name,
    u.membership_tier,
    h.total_orders,
    h.total_amount,
    h.avg_amount
FROM high_spending_users h
JOIN users u ON h.user_id = u.user_id
ORDER BY h.order_month DESC, h.total_amount DESC;
