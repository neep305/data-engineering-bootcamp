-- ==============================================================================
-- Week 10 - Level 1 - 실습 01: BigQuery 파티셔닝(Partitioning) & 클러스터링(Clustering) DDL
-- 대상 플랫폼: Google BigQuery (Standard SQL)
-- ==============================================================================
-- 설명:
--   event_date 컬럼을 기준으로 일자별 파티셔닝하고, region/user_id 로 클러스터링하여
--   쿼리 시 불필요한 파티션/블록 스캔을 차단(Partition Pruning)합니다.
--   BigQuery 는 스캔한 바이트 수에 따라 과금되므로 파티셔닝은 곧 비용 절감입니다.
--
-- 참고: 테이블은 run.py 가 default_dataset 을 지정하므로 데이터셋 접두어 없이
--       테이블 이름만 사용합니다. (예: {BQ_PROJECT_ID}.{BQ_DATASET}.dw_event_logs_partitioned)

CREATE OR REPLACE TABLE dw_event_logs_partitioned (
    event_id      STRING  NOT NULL,
    event_date    DATE    NOT NULL,
    user_id       STRING  NOT NULL,
    region        STRING  NOT NULL,
    event_type    STRING  NOT NULL,
    amount        NUMERIC NOT NULL,
    metadata_json JSON
)
PARTITION BY event_date
CLUSTER BY region, user_id
OPTIONS (
    description = "일자 파티션 + region/user_id 클러스터링 이벤트 로그",
    -- require_partition_filter = TRUE 로 두면 파티션 필터 없는 쿼리를 원천 차단할 수 있습니다.
    -- (실습 02 에서 풀스캔 비교를 위해 여기서는 FALSE 로 둡니다.)
    require_partition_filter = FALSE
);

INSERT INTO dw_event_logs_partitioned
    (event_id, event_date, user_id, region, event_type, amount, metadata_json)
VALUES
    ('EVT_1', DATE '2026-08-30', 'U_101', 'KR', 'PURCHASE', NUMERIC '50000',  JSON '{"device":"ios"}'),
    ('EVT_2', DATE '2026-08-30', 'U_102', 'US', 'VIEW',     NUMERIC '0',      JSON '{"device":"android"}'),
    ('EVT_3', DATE '2026-08-31', 'U_101', 'KR', 'PURCHASE', NUMERIC '120000', JSON '{"device":"web"}');

-- 파티션 필터(event_date) + 클러스터 필터(region)를 함께 사용하는 최적 조회
SELECT event_id, user_id, amount
FROM dw_event_logs_partitioned
WHERE event_date = DATE '2026-08-30'
  AND region = 'KR';
