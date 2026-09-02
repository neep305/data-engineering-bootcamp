-- ==============================================================================
-- Week 10 - Level 3 - 실습 02: 비용 90% 절감 최적화 쿼리 (Cost Optimized Query)
-- ==============================================================================

CREATE TABLE IF NOT EXISTS large_dw_table (
    event_date DATE,
    user_id TEXT,
    amount INT,
    col_unused_1 TEXT,
    col_unused_2 TEXT
);
CREATE INDEX IF NOT EXISTS idx_dw_cost_opt ON large_dw_table(event_date, user_id);

INSERT INTO large_dw_table VALUES ('2026-08-30', 'U1', 50000, 'x'*100, 'y'*100);

-- ✅ [비용 최적화] 1) 필요한 컬럼만 지정(SELECT user_id, amount), 2) 파티션 범위 조건 명시
SELECT user_id, SUM(amount) AS total_amount
FROM large_dw_table
WHERE event_date >= '2026-08-01' AND event_date < '2026-09-01'
GROUP BY user_id;
