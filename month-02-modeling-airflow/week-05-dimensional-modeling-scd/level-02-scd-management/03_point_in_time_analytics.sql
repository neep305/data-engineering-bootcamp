-- ==============================================================================
-- Week 05 - Level 2 - 실습 03: SCD Type 2 시점 스냅샷(Point-in-time) 정확한 조인 분석
-- ==============================================================================
-- 설명:
--   고객이 2026-03월(SILVER 등급)에 구매한 주문은 2026-03월 당시의 상태로 조인되어야 하며,
--   2026-08월(GOLD 등급, 부산)에 구매한 주문은 변경된 최신 상태로 정확히 조인되어야 합니다.

CREATE TABLE IF NOT EXISTS orders_history (
    order_id VARCHAR(50) PRIMARY KEY,
    customer_id VARCHAR(50) NOT NULL,
    order_date DATE NOT NULL,
    order_amount NUMERIC(12, 2) NOT NULL
);

INSERT INTO orders_history VALUES
    ('ORD_01', 'CUST_101', '2026-03-15', 50000),  -- 3월: SILVER / Seoul
    ('ORD_02', 'CUST_101', '2026-06-20', 120000), -- 6월: GOLD / Seoul
    ('ORD_03', 'CUST_101', '2026-08-25', 85000);  -- 8월: GOLD / Busan

-- 시점 조인 쿼리: order_date BETWEEN effective_from AND effective_to
SELECT 
    o.order_id,
    o.order_date,
    o.order_amount,
    d.customer_sk,
    d.customer_name,
    d.tier AS tier_at_purchase_time,
    d.city AS city_at_purchase_time
FROM orders_history o
JOIN dim_customer_scd2 d 
  ON o.customer_id = d.customer_id
 AND o.order_date BETWEEN d.effective_from AND d.effective_to
ORDER BY o.order_date;
