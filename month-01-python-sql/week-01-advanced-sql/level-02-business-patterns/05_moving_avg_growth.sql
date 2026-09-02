-- ==============================================================================
-- Level 2 - Practice 05: 7-Day Moving Average & Week-over-Week Growth Rate
-- Standard: PostgreSQL 12+ (Compatible with Snowflake, BigQuery, Spark SQL)
-- ==============================================================================
-- 📋 Problem Statement (서술형 실무 시나리오 지문):
--   재무팀에서 채널별 일별 매출의 단기 추세와 주간 성장세를 파악할 수 있는
--   시계열 분석 리포트를 요청했습니다. 일별 매출 실적 테이블(`daily_revenue`)을 활용하여
--   각 채널 내에서 7일 이동 평균 매출(`avg_7d`, 당일 포함 직전 7일, 정수 반올림),
--   7일 전 매출(`revenue_7d_ago`, LAG 7), 전주 대비 성장률(`wow_growth_rate`, %)을
--   산출하여 `channel ASC, rev_date ASC` 순으로 출력하세요.
-- ==============================================================================

-- Single-pass window function query
SELECT
    rev_date,
    channel,
    revenue,
    ROUND(AVG(revenue) OVER (
        PARTITION BY channel ORDER BY rev_date
        ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    )) AS avg_7d,
    LAG(revenue, 7) OVER (
        PARTITION BY channel ORDER BY rev_date
    ) AS revenue_7d_ago,
    CASE
        WHEN LAG(revenue, 7) OVER (PARTITION BY channel ORDER BY rev_date) IS NOT NULL
        THEN ROUND(
            (revenue - LAG(revenue, 7) OVER (PARTITION BY channel ORDER BY rev_date)) * 100.0
            / LAG(revenue, 7) OVER (PARTITION BY channel ORDER BY rev_date),
            1
        ) || '%'
        ELSE NULL
    END AS wow_growth_rate
FROM daily_revenue
ORDER BY channel ASC, rev_date ASC;
