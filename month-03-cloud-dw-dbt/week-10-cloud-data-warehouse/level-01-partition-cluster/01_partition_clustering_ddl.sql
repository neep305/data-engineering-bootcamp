-- ==============================================================================
-- Week 10 - Level 1 - 실습 01: 클라우드 DW 파티셔닝(Partitioning) & 클러스터링(Clustering) DDL
-- ==============================================================================
-- 설명:
--   BigQuery / Snowflake / Redshift에서 일자별 파티셔닝과 유저/지역별 클러스터링을 적용하여
--   쿼리 시 수 테라바이트의 불필요한 스캔을 방지(Partition Pruning)합니다.

CREATE TABLE IF NOT EXISTS dw_event_logs_partitioned (
    event_id VARCHAR(50) PRIMARY KEY,
    event_date DATE NOT NULL,
    user_id VARCHAR(50) NOT NULL,
    region VARCHAR(30) NOT NULL,
    event_type VARCHAR(50) NOT NULL,
    amount NUMERIC(12, 2) NOT NULL,
    metadata_json TEXT
);

-- 인덱스로 클라우드 DW 파티션/클러스터링 시뮬레이션
CREATE INDEX IF NOT EXISTS idx_dw_events_date_cluster ON dw_event_logs_partitioned(event_date, region, user_id);

INSERT INTO dw_event_logs_partitioned VALUES
    ('EVT_1', '2026-08-30', 'U_101', 'KR', 'PURCHASE', 50000, '{"device": "ios"}'),
    ('EVT_2', '2026-08-30', 'U_102', 'US', 'VIEW', 0, '{"device": "android"}'),
    ('EVT_3', '2026-08-31', 'U_101', 'KR', 'PURCHASE', 120000, '{"device": "web"}');

SELECT * FROM dw_event_logs_partitioned WHERE event_date = '2026-08-30' AND region = 'KR';
