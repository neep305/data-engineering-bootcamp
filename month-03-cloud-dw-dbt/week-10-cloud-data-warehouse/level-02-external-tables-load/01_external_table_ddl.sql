-- ==============================================================================
-- Week 10 - Level 2 - 실습 01: 클라우드 외부 테이블 (External Table) 모델링
-- ==============================================================================
-- 설명:
--   DW 스토리지로 데이터를 적재하지 않고 S3/GCS에 저장된 Parquet/CSV 데이터를 즉시 쿼리합니다.

-- BigQuery/Snowflake 스타일 External Table 시뮬레이션
CREATE TABLE IF NOT EXISTS ext_s3_clickstream (
    event_timestamp TIMESTAMP,
    user_id VARCHAR(50),
    url_path VARCHAR(200),
    http_status INT,
    source_file_location TEXT
);

INSERT INTO ext_s3_clickstream VALUES
    ('2026-08-30 14:00:00', 'U1', '/product/101', 200, 's3://de-lake/raw/click_01.parquet'),
    ('2026-08-30 14:05:00', 'U2', '/cart', 200, 's3://de-lake/raw/click_01.parquet');

SELECT user_id, url_path, source_file_location 
FROM ext_s3_clickstream;
