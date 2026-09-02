-- ==============================================================================
-- 🟡 Level 2: 비즈니스 패턴 SQL 실습을 위한 DDL 및 더미 데이터 주입 스크립트
-- 표준 기준: PostgreSQL 12+ (MySQL, SQLite 등 호환)
-- ==============================================================================

-- 1. 웹 로그 이벤트 테이블 (user_web_events - 세션화 실습용)
DROP TABLE IF EXISTS user_web_events CASCADE;
CREATE TABLE user_web_events (
    event_id INT PRIMARY KEY,
    user_id VARCHAR(20) NOT NULL,
    event_name VARCHAR(50) NOT NULL,
    event_time TIMESTAMP NOT NULL
);

INSERT INTO user_web_events (event_id, user_id, event_name, event_time) VALUES
    (1, 'user_A', 'page_view', '2026-08-30 09:00:00'),
    (2, 'user_A', 'click_banner', '2026-08-30 09:05:00'),
    (3, 'user_A', 'add_to_cart', '2026-08-30 09:12:00'),
    -- 35분 공백 (30분 무활동 초과 -> 신규 세션 분할 지점)
    (4, 'user_A', 'page_view', '2026-08-30 09:47:00'),
    (5, 'user_A', 'purchase', '2026-08-30 09:55:00'),
    (6, 'user_B', 'page_view', '2026-08-30 10:00:00'),
    (7, 'user_B', 'scroll_down', '2026-08-30 10:10:00');


-- 2. 유저 일별 로그인 이력 테이블 (user_daily_logins - 코호트 리텐션 실습용)
DROP TABLE IF EXISTS user_daily_logins CASCADE;
CREATE TABLE user_daily_logins (
    user_id VARCHAR(20) NOT NULL,
    active_date DATE NOT NULL
);

INSERT INTO user_daily_logins (user_id, active_date) VALUES
    ('u_1', '2026-06-15'), ('u_1', '2026-07-10'), ('u_1', '2026-08-05'),
    ('u_2', '2026-06-20'), ('u_2', '2026-07-22'),
    ('u_3', '2026-06-25'),
    ('u_4', '2026-07-01'), ('u_4', '2026-08-12'),
    ('u_5', '2026-07-15'),
    ('u_6', '2026-08-01');


-- 3. 지역/카테고리별 매출 테이블 (regional_sales - 다차원 ROLLUP 실습용)
DROP TABLE IF EXISTS regional_sales CASCADE;
CREATE TABLE regional_sales (
    region VARCHAR(30) NOT NULL,
    category VARCHAR(30) NOT NULL,
    amount INT NOT NULL
);

INSERT INTO regional_sales (region, category, amount) VALUES
    ('Seoul', 'Fashion', 120000),
    ('Seoul', 'Digital', 450000),
    ('Seoul', 'Food', 80000),
    ('Busan', 'Fashion', 90000),
    ('Busan', 'Digital', 210000),
    ('Gyeonggi', 'Food', 150000);


-- 4. 일별 매출 실적 테이블 (daily_revenue - 이동 평균 & 성장률 실습용)
DROP TABLE IF EXISTS daily_revenue CASCADE;
CREATE TABLE daily_revenue (
    rev_date DATE NOT NULL,
    channel VARCHAR(20) NOT NULL,
    revenue INT NOT NULL
);

INSERT INTO daily_revenue (rev_date, channel, revenue) VALUES
    ('2026-08-01', 'Online',  100000),
    ('2026-08-02', 'Online',  120000),
    ('2026-08-03', 'Online',   95000),
    ('2026-08-04', 'Online',  110000),
    ('2026-08-05', 'Online',  130000),
    ('2026-08-06', 'Online',  105000),
    ('2026-08-07', 'Online',  140000),
    ('2026-08-08', 'Online',  125000),
    ('2026-08-09', 'Online',  135000),
    ('2026-08-10', 'Online',  115000),
    ('2026-08-11', 'Online',  150000),
    ('2026-08-12', 'Online',  145000),
    ('2026-08-13', 'Online',  160000),
    ('2026-08-14', 'Online',  155000),
    ('2026-08-01', 'Offline',  50000),
    ('2026-08-02', 'Offline',  55000),
    ('2026-08-03', 'Offline',  48000),
    ('2026-08-04', 'Offline',  60000),
    ('2026-08-05', 'Offline',  52000),
    ('2026-08-06', 'Offline',  58000),
    ('2026-08-07', 'Offline',  65000),
    ('2026-08-08', 'Offline',  62000),
    ('2026-08-09', 'Offline',  70000),
    ('2026-08-10', 'Offline',  55000),
    ('2026-08-11', 'Offline',  68000),
    ('2026-08-12', 'Offline',  72000),
    ('2026-08-13', 'Offline',  75000),
    ('2026-08-14', 'Offline',  80000);
