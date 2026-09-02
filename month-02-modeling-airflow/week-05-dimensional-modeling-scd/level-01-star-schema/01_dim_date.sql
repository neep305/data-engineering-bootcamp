-- ==============================================================================
-- Week 05 - Level 1 - 실습 01: 날짜 차원 테이블(Dim Date) 생성 및 데이터 채우기
-- ==============================================================================
-- 설명:
--   BI 및 DW 쿼리에서 요일, 주차, 분기, 주말여부, 회계연도 등을 즉시 필터링하기 위한 핵심 차원 테이블입니다.

CREATE TABLE IF NOT EXISTS dim_date (
    date_id INT PRIMARY KEY,              -- YYYYMMDD (예: 20260830)
    full_date DATE NOT NULL,              -- YYYY-MM-DD
    year INT NOT NULL,
    quarter INT NOT NULL,
    month INT NOT NULL,
    month_name VARCHAR(20) NOT NULL,
    day INT NOT NULL,
    day_of_week INT NOT NULL,             -- 0: 일요일, 1: 월요일 ...
    day_name VARCHAR(20) NOT NULL,
    is_weekend INT NOT NULL,              -- 1: 주말, 0: 주중
    is_holiday INT DEFAULT 0
);

-- 샘플 데이터 주입
INSERT INTO dim_date VALUES
    (20260828, '2026-08-28', 2026, 3, 8, 'August', 28, 5, 'Friday', 0, 0),
    (20260829, '2026-08-29', 2026, 3, 8, 'August', 29, 6, 'Saturday', 1, 0),
    (20260830, '2026-08-30', 2026, 3, 8, 'August', 30, 0, 'Sunday', 1, 0),
    (20260831, '2026-08-31', 2026, 3, 8, 'August', 31, 1, 'Monday', 0, 0);

SELECT date_id, full_date, year, quarter, month_name, day_name, is_weekend 
FROM dim_date;
