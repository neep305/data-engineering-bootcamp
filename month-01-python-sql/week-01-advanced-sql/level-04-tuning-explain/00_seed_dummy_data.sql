-- ==============================================================================
-- 🔴 Level 4: 쿼리 실행 계획 및 인덱스 튜닝 실습을 위한 50,000건 대용량 데이터 생성
-- 표준 기준: PostgreSQL 12+ (내장 고속 generate_series 함수 사용)
-- ==============================================================================
-- 💡 DBMS별 대용량 연속 수열 생성 비교:
--   - PostgreSQL: generate_series(1, 50000) (가장 빠름)
--   - SQLite / MySQL 8.0+: WITH RECURSIVE generate_series(n) AS (...)
--   - Snowflake: TABLE(GENERATOR(ROWCOUNT => 50000))
-- ==============================================================================

DROP TABLE IF EXISTS big_orders CASCADE;
CREATE TABLE big_orders (
    order_id INTEGER PRIMARY KEY,
    user_id VARCHAR(30) NOT NULL,
    amount INT NOT NULL,
    status VARCHAR(20) NOT NULL,
    ordered_at TIMESTAMP NOT NULL
);

-- [PostgreSQL 고유 generate_series 활용 50,000건 대용량 더미 데이터 고속 생성]
INSERT INTO big_orders (order_id, user_id, amount, status, ordered_at)
SELECT 
    gs AS order_id,
    'user_' || (floor(random() * 2000) + 1)::INT AS user_id,
    (floor(random() * 499) + 1)::INT * 1000 AS amount,
    (ARRAY['COMPLETED', 'PENDING', 'CANCELLED', 'REFUNDED'])[floor(random() * 4 + 1)::INT] AS status,
    TIMESTAMP '2026-08-01 00:00:00' 
      + (floor(random() * 28) || ' days')::INTERVAL 
      + (floor(random() * 24) || ' hours')::INTERVAL AS ordered_at
FROM generate_series(1, 50000) AS gs;

/*
-- 💡 [참고] generate_series()를 지원하지 않는 데이터베이스(예: SQLite/MySQL 8+)용 재귀 CTE 패턴:
WITH RECURSIVE generate_series_cte(n) AS (
    SELECT 1 UNION ALL SELECT n + 1 FROM generate_series_cte WHERE n < 50000
)
INSERT INTO big_orders (order_id, user_id, amount, status, ordered_at)
SELECT 
    n,
    'user_' || ((abs(random()) % 2000) + 1),
    ((abs(random()) % 499) + 1) * 1000,
    CASE (abs(random()) % 4) WHEN 0 THEN 'COMPLETED' WHEN 1 THEN 'PENDING' WHEN 2 THEN 'CANCELLED' ELSE 'REFUNDED' END,
    strftime('%Y-%m-%d %H:%M:%S', '2026-08-01 00:00:00', '+' || (abs(random()) % 28) || ' days', '+' || (abs(random()) % 24) || ' hours')
FROM generate_series_cte;
*/
