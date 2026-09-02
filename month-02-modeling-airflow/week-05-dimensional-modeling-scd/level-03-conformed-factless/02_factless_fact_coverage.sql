-- ==============================================================================
-- Week 05 - Level 3 - 실습 02: 무측도 팩트 테이블 (Factless Fact Table)
-- ==============================================================================
-- 설명:
--   매출액 같은 수치형 측정값(Measure)은 없지만, "어떤 프로모션에 어떤 상품이 노출되었는가(Coverage)"
--   또는 "어떤 학생이 어떤 수업에 출석했는가(Event Attendance)"와 같은 관계 및 이벤트 발생 자체를 기록합니다.

-- 1. 프로모션 커버리지 무측도 팩트 테이블
CREATE TABLE IF NOT EXISTS factless_promotion_coverage (
    promotion_id VARCHAR(50) NOT NULL,
    product_id VARCHAR(50) NOT NULL,
    date_key INT NOT NULL,
    PRIMARY KEY (promotion_id, product_id, date_key)
);

INSERT INTO factless_promotion_coverage VALUES
    ('PROMO_FALL', 'PROD_01', 20260830),
    ('PROMO_FALL', 'PROD_02', 20260830),
    ('PROMO_FALL', 'PROD_03', 20260830);

-- 2. 실제 판매 팩트 테이블
CREATE TABLE IF NOT EXISTS sample_sales (
    order_id VARCHAR(50) PRIMARY KEY,
    product_id VARCHAR(50),
    date_key INT,
    amount INT
);
INSERT INTO sample_sales VALUES
    ('ORD_1', 'PROD_01', 20260830, 50000),
    ('ORD_2', 'PROD_02', 20260830, 80000);
    -- PROD_03은 프로모션 대상이었으나 판매되지 않음

-- 3. 프로모션 대상 중 '판매가 전혀 발생하지 않은 미판매 상품(Non-selling Products)' 분석
SELECT 
    c.promotion_id,
    c.product_id AS unsold_product_id,
    c.date_key
FROM factless_promotion_coverage c
LEFT JOIN sample_sales s 
  ON c.product_id = s.product_id AND c.date_key = s.date_key
WHERE s.order_id IS NULL;
