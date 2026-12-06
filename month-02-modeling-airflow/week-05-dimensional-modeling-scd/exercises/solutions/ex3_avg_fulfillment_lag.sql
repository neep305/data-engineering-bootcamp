-- [Week 05 Level 3 과제 정답] 결제→출고 평균 소요 일수 AVG(fulfillment_lag_days) 추가
-- ==============================================================================
-- Week 05 - Level 3 - 실습 03: 누적 스냅샷 팩트 테이블 (Accumulating Snapshot Fact)
-- ==============================================================================
-- 설명:
--   주문 수명주기(주문 ➔ 결제 ➔ 출고 ➔ 배송)의 여러 마일스톤 날짜를 단일 행에 갱신(Update)해가며
--   단계별 소요 시간(Lead Time, 병목 구간)을 측정하는 팩트 모델입니다.

CREATE TABLE IF NOT EXISTS fact_order_fulfillment_snapshot (
    order_id VARCHAR(50) PRIMARY KEY,
    customer_id VARCHAR(50),
    order_date DATE NOT NULL,
    payment_date DATE,
    shipped_date DATE,
    delivery_date DATE,
    order_amount INT,
    -- 리드타임 계산 필드 (일 단위)
    payment_lag_days INT,
    fulfillment_lag_days INT,
    shipping_lag_days INT,
    total_lead_time_days INT
);

-- 초기 주문 발생 적재
INSERT INTO fact_order_fulfillment_snapshot 
(order_id, customer_id, order_date, order_amount)
VALUES ('ORD-501', 'CUST_A', '2026-08-20', 120000);

-- 8월 21일: 결제 완료 갱신
UPDATE fact_order_fulfillment_snapshot
SET payment_date = '2026-08-21',
    payment_lag_days = julianday('2026-08-21') - julianday(order_date)
WHERE order_id = 'ORD-501';

-- 8월 23일: 출고 완료 갱신
UPDATE fact_order_fulfillment_snapshot
SET shipped_date = '2026-08-23',
    fulfillment_lag_days = julianday('2026-08-23') - julianday(payment_date)
WHERE order_id = 'ORD-501';

-- 8월 25일: 최종 배송 완료 갱신
UPDATE fact_order_fulfillment_snapshot
SET delivery_date = '2026-08-25',
    shipping_lag_days = julianday('2026-08-25') - julianday(shipped_date),
    total_lead_time_days = julianday('2026-08-25') - julianday(order_date)
WHERE order_id = 'ORD-501';

SELECT 
    order_id, 
    order_date, 
    payment_date, 
    shipped_date, 
    delivery_date,
    payment_lag_days,
    fulfillment_lag_days,
    shipping_lag_days,
    total_lead_time_days
FROM fact_order_fulfillment_snapshot;

-- ==============================================================================
-- [과제] 결제부터 출고까지 평균 소요 일수
-- 평균이 의미 있도록 마일스톤 진행 단계가 다른 주문 3건을 추가합니다.
-- 아직 출고되지 않은 주문(fulfillment_lag_days IS NULL)은 AVG 계산에서 자동 제외됩니다.
-- ==============================================================================
INSERT INTO fact_order_fulfillment_snapshot (order_id, customer_id, order_date, payment_date, shipped_date, order_amount)
VALUES
    ('ORD-502', 'CUST_B', '2026-08-21', '2026-08-21', '2026-08-26', 54000),  -- 결제 후 5일 뒤 출고
    ('ORD-503', 'CUST_C', '2026-08-22', '2026-08-23', '2026-08-24', 89000),  -- 결제 후 1일 뒤 출고
    ('ORD-504', 'CUST_D', '2026-08-24', '2026-08-24', NULL,         15000);  -- 미출고

UPDATE fact_order_fulfillment_snapshot
SET payment_lag_days = julianday(payment_date) - julianday(order_date),
    fulfillment_lag_days = julianday(shipped_date) - julianday(payment_date)
WHERE order_id IN ('ORD-502', 'ORD-503', 'ORD-504');

SELECT
    COUNT(*) AS total_orders,
    COUNT(fulfillment_lag_days) AS shipped_orders,
    ROUND(AVG(fulfillment_lag_days), 2) AS avg_fulfillment_lag_days
FROM fact_order_fulfillment_snapshot;
