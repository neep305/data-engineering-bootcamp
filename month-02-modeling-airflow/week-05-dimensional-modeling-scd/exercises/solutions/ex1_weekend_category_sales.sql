-- [Week 05 Level 1 과제 정답] 기존 실습 쿼리 아래에 '2026년 8월 주말 카테고리별 총 매출' 집계 쿼리 추가
-- ==============================================================================
-- Week 05 - Level 1 - 실습 03: 스타 스키마 팩트 테이블(Fact Sales) 및 다차원 조인 분석
-- ==============================================================================

CREATE TABLE IF NOT EXISTS fact_sales (
    sales_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id VARCHAR(50) NOT NULL,
    date_id INT NOT NULL,
    user_sk INT NOT NULL,
    product_sk INT NOT NULL,
    quantity INT NOT NULL,
    unit_price NUMERIC(12, 2) NOT NULL,
    discount_amount NUMERIC(12, 2) DEFAULT 0,
    sales_amount NUMERIC(12, 2) NOT NULL,
    FOREIGN KEY (date_id) REFERENCES dim_date(date_id),
    FOREIGN KEY (user_sk) REFERENCES dim_user(user_sk),
    FOREIGN KEY (product_sk) REFERENCES dim_product(product_sk)
);

INSERT INTO fact_sales (order_id, date_id, user_sk, product_sk, quantity, unit_price, discount_amount, sales_amount) VALUES
    ('ORD-20260830-01', 20260830, 1, 1, 2, 65000, 5000, 125000),
    ('ORD-20260830-02', 20260830, 1, 2, 1, 145000, 0, 145000),
    ('ORD-20260830-03', 20260830, 2, 3, 1, 320000, 20000, 300000),
    ('ORD-20260831-01', 20260831, 3, 1, 1, 65000, 0, 65000);

-- 다차원 스타 스키마 집계 쿼리
SELECT 
    d.year,
    d.month_name,
    u.city AS customer_city,
    u.membership_tier,
    p.category_l1 AS product_category,
    p.product_name,
    SUM(f.quantity) AS total_quantity,
    SUM(f.sales_amount) AS total_revenue
FROM fact_sales f
JOIN dim_date d ON f.date_id = d.date_id
JOIN dim_user u ON f.user_sk = u.user_sk
JOIN dim_product p ON f.product_sk = p.product_sk
GROUP BY d.year, d.month_name, u.city, u.membership_tier, p.category_l1, p.product_name
ORDER BY total_revenue DESC;

-- ==============================================================================
-- [과제] 2026년 8월 주말(is_weekend = 1)에 발생한 카테고리별 총 매출액
-- 핵심: 날짜 조건은 팩트의 date_id 숫자 범위가 아니라 dim_date 속성(year, month, is_weekend)으로 거른다.
-- ==============================================================================
SELECT
    p.category_l1 AS product_category,
    COUNT(DISTINCT f.order_id) AS order_count,
    SUM(f.sales_amount) AS weekend_revenue
FROM fact_sales f
JOIN dim_date d ON f.date_id = d.date_id
JOIN dim_product p ON f.product_sk = p.product_sk
WHERE d.year = 2026
  AND d.month = 8
  AND d.is_weekend = 1
GROUP BY p.category_l1
ORDER BY weekend_revenue DESC;
