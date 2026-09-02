-- ==============================================================================
-- Level 3 - Practice 01: Idempotent Data Ingestion (UPSERT via ON CONFLICT)
-- Standard: PostgreSQL 12+ (Compatible with SQLite, BigQuery, Snowflake MERGE)
-- ==============================================================================
-- 📋 Problem Statement (서술형 실무 시나리오 지문):
--   일별 배치 수집 파이프라인에서 원천 시스템의 고객 정보 변경분을 타겟 데이터 웨어하우스 차원 테이블(`dim_customers`)에 안전하게 동기화해야 합니다.
--   네트워크 장애나 워크플로우 재시도로 인해 파이프라인이 여러 번 중복 실행되더라도 PK 충돌 에러나 데이터 중복이 발생하지 않는 멱등성(Idempotency)을 보장해야 합니다.
--   신규 인입 데이터(`staging_customers`)를 `dim_customers`에 적재하되, 이미 존재하는 `customer_id`인 경우 최신 고객명(`customer_name`), 이메일(`email`),
--   거주 도시(`city`)를 갱신하고 수정 시각(`updated_at`)을 현재 시각으로 갱신하는 PostgreSQL `ON CONFLICT (customer_id) DO UPDATE` UPSERT 쿼리를 작성하고,
--   적재 결과를 `customer_id ASC` 순으로 조회하여 검증하세요.
-- ==============================================================================

-- [1] Idempotent UPSERT from staging to target dimension
INSERT INTO dim_customers (customer_id, customer_name, email, city, updated_at)
SELECT 
    customer_id, 
    customer_name, 
    email, 
    city, 
    CURRENT_TIMESTAMP
FROM staging_customers
ON CONFLICT (customer_id) DO UPDATE SET
    customer_name = EXCLUDED.customer_name,
    email = EXCLUDED.email,
    city = EXCLUDED.city,
    updated_at = CURRENT_TIMESTAMP;

-- [2] Verify loaded state
SELECT customer_id, customer_name, email, city, updated_at
FROM dim_customers
ORDER BY customer_id;
