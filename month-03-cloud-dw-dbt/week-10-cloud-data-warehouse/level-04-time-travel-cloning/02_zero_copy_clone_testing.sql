-- ==============================================================================
-- Week 10 - Level 4 - 실습 02: Snowflake 제로 카피 복제 (Zero-Copy Cloning)
-- 대상 플랫폼: Snowflake
-- ==============================================================================
-- 설명:
--   CREATE TABLE ... CLONE 은 물리 데이터를 복사하지 않고 메타데이터 포인터만
--   공유합니다. 따라서 100TB 급 프로덕션 테이블도 수 초 만에, 추가 스토리지
--   비용 없이 개발/테스트용으로 복제할 수 있습니다. 복제본에 쓰기가 발생한
--   블록만 새로 저장(Copy-on-Write)됩니다.

-- 1) 프로덕션 마트 준비
CREATE OR REPLACE TABLE prod_sales_mart (
    order_id   STRING,
    order_date DATE,
    amount     NUMBER
);
INSERT INTO prod_sales_mart VALUES
    ('O1', '2026-09-01', 250000),
    ('O2', '2026-09-02', 130000),
    ('O3', '2026-09-03', 90000);

-- 2) Zero-Copy Clone: 스토리지 복제 없이 즉시 복제본 생성
CREATE OR REPLACE TABLE dev_sales_mart CLONE prod_sales_mart;

-- 3) 복제본은 독립적: 복제본을 수정해도 원본(prod)은 영향받지 않음 (Copy-on-Write)
UPDATE dev_sales_mart SET amount = 0 WHERE order_id = 'O1';

-- 4) 원본 vs 복제본 비교 (O1 의 amount 가 서로 다름을 확인)
SELECT 'PROD' AS env, order_id, amount FROM prod_sales_mart
UNION ALL
SELECT 'DEV_CLONE' AS env, order_id, amount FROM dev_sales_mart
ORDER BY order_id, env;

-- 참고) Time Travel + Clone 조합: 과거 시점 상태로 복제 가능
--   CREATE TABLE restore_mart CLONE prod_sales_mart AT(OFFSET => -3600);
