-- ==============================================================================
-- Week 10 - Level 2 - 실습 02: 고속 벌크 로드 (Snowflake COPY INTO)
-- 대상 플랫폼: Snowflake
-- ==============================================================================
-- 설명:
--   외부 스테이지(@ext_clickstream_stage)의 Parquet 파일을 DW 내부 관리 테이블로
--   대량 복사(Bulk Load)합니다. COPY INTO 는 Snowflake 의 표준 고속 적재 명령입니다.

-- 1) 내부 관리 테이블 생성
CREATE TABLE IF NOT EXISTS dw_managed_clickstream (
    event_timestamp TIMESTAMP_NTZ,
    user_id         STRING,
    url_path        STRING,
    http_status     NUMBER,
    loaded_at       TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
);

-- 2) COPY INTO + 변환(transform) 적재
--    - Parquet 는 단일 VALUE 컬럼($1)으로 들어오므로 컬럼을 추출/캐스팅합니다.
--    - COPY INTO 는 로드 메타데이터를 추적하여, 이미 적재된 동일 파일은
--      기본적으로 다시 적재하지 않습니다(FORCE=FALSE). => 중복 적재 방지.
COPY INTO dw_managed_clickstream (event_timestamp, user_id, url_path, http_status)
FROM (
    SELECT
        $1:event_timestamp::TIMESTAMP_NTZ,
        $1:user_id::STRING,
        $1:url_path::STRING,
        $1:http_status::NUMBER
    FROM @ext_clickstream_stage
)
    FILE_FORMAT = (FORMAT_NAME = parquet_format)
    ON_ERROR = 'CONTINUE';

-- 3) 적재 결과 확인
SELECT user_id, url_path, http_status, loaded_at
FROM dw_managed_clickstream
LIMIT 10;
