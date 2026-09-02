-- ==============================================================================
-- Week 05 - Level 3 - 실습 01: 일치 차원(Conformed Dimension) 및 버스 매트릭스(Bus Matrix)
-- ==============================================================================
-- 설명:
--   전사 데이터 웨어하우스에서 영업(Sales Fact)과 재고(Inventory Fact)가 동일한 일치 차원(Dim Date, Dim Product)을
--   공유하여 사일로(Silo)를 방지하고 부서 간 교차 분석을 가능하게 합니다.

CREATE TABLE IF NOT EXISTS shared_dim_product (
    product_id VARCHAR(50) PRIMARY KEY,
    product_name VARCHAR(100),
    category VARCHAR(50)
);
INSERT INTO shared_dim_product VALUES
    ('P_A', 'Wireless Headset', 'Audio'),
    ('P_B', 'Smart Watch', 'Wearables');

CREATE TABLE IF NOT EXISTS fact_daily_sales (
    date_key INT,
    product_id VARCHAR(50),
    units_sold INT,
    revenue INT,
    PRIMARY KEY (date_key, product_id)
);
INSERT INTO fact_daily_sales VALUES (20260830, 'P_A', 15, 1500000), (20260830, 'P_B', 8, 2400000);

CREATE TABLE IF NOT EXISTS fact_daily_inventory (
    date_key INT,
    product_id VARCHAR(50),
    stock_on_hand INT,
    warehouse_id VARCHAR(20),
    PRIMARY KEY (date_key, product_id, warehouse_id)
);
INSERT INTO fact_daily_inventory VALUES (20260830, 'P_A', 120, 'WH_SEOUL'), (20260830, 'P_B', 40, 'WH_SEOUL');

-- 일치 차원(shared_dim_product)을 통한 판매 vs 재고 통합 모니터링
SELECT 
    p.product_name,
    p.category,
    s.units_sold,
    s.revenue,
    i.stock_on_hand,
    ROUND(CAST(i.stock_on_hand AS FLOAT) / s.units_sold, 1) AS days_of_supply
FROM shared_dim_product p
JOIN fact_daily_sales s ON p.product_id = s.product_id AND s.date_key = 20260830
JOIN fact_daily_inventory i ON p.product_id = i.product_id AND i.date_key = 20260830;
