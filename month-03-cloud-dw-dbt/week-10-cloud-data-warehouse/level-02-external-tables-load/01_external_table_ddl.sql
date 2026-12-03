-- ==============================================================================
-- Week 10 - Level 2 - 실습 01: Snowflake 외부 스테이지 & 외부 테이블 (External Table)
-- 대상 플랫폼: Snowflake
-- ==============================================================================
-- 설명:
--   DW 내부로 데이터를 적재하지 않고, S3/GCS/Azure 에 있는 Parquet 파일을 외부
--   테이블로 직접 쿼리합니다. run.py 가 SNOWFLAKE_DATABASE/SCHEMA 컨텍스트를 잡아줍니다.
--
--   ⚠️ 아래 URL 과 STORAGE_INTEGRATION 은 학습자 소유의 버킷/통합 객체로 바꿔야
--      실제 데이터가 조회됩니다. (Storage Integration 은 키 노출 없는 권장 방식입니다.)

-- 1) 파일 포맷 정의 (Parquet)
CREATE OR REPLACE FILE FORMAT parquet_format
    TYPE = PARQUET;

-- 2) 외부 스테이지 생성 (프로덕션에서는 STORAGE_INTEGRATION 사용 권장)
CREATE OR REPLACE STAGE ext_clickstream_stage
    URL = 's3://de-lake/raw/'
    -- STORAGE_INTEGRATION = my_s3_integration   -- 실제 계정에서 생성 후 주석 해제
    FILE_FORMAT = parquet_format
    COMMENT = 'Week10 실습용 클릭스트림 외부 스테이지';

-- 3) 외부 테이블 생성 (스테이지의 Parquet 를 스키마-온-리드로 매핑)
CREATE OR REPLACE EXTERNAL TABLE ext_s3_clickstream (
    event_timestamp      TIMESTAMP_NTZ AS (VALUE:event_timestamp::TIMESTAMP_NTZ),
    user_id              STRING        AS (VALUE:user_id::STRING),
    url_path             STRING        AS (VALUE:url_path::STRING),
    http_status          NUMBER        AS (VALUE:http_status::NUMBER),
    source_file_location STRING        AS (METADATA$FILENAME)
)
    LOCATION = @ext_clickstream_stage
    FILE_FORMAT = parquet_format
    AUTO_REFRESH = FALSE;

-- 4) 외부 테이블 직접 조회 (스토리지 적재 없이 S3 파일을 그대로 읽음)
SELECT user_id, url_path, source_file_location
FROM ext_s3_clickstream
LIMIT 10;
