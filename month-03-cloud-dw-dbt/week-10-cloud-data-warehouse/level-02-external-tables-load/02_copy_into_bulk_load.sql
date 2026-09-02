-- ==============================================================================
-- Week 10 - Level 2 - 실습 02: 고속 벌크 로드 (COPY INTO / External Stage Load)
-- ==============================================================================
-- 설명:
--   외부 테이블(ext_s3_clickstream)로부터 DW 내부 전용 관리 테이블로 데이터를 대량 복사(Bulk Load)합니다.

CREATE TABLE IF NOT EXISTS dw_managed_clickstream (
    event_timestamp TIMESTAMP,
    user_id VARCHAR(50),
    url_path VARCHAR(200),
    http_status INT,
    loaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- COPY INTO 시뮬레이션
INSERT INTO dw_managed_clickstream (event_timestamp, user_id, url_path, http_status)
SELECT event_timestamp, user_id, url_path, http_status
FROM ext_s3_clickstream
WHERE http_status = 200;

SELECT user_id, url_path, http_status, loaded_at 
FROM dw_managed_clickstream;
