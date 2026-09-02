-- ==============================================================================
-- Month 1 종합 미션: Data Warehouse DDL 초기화 스크립트
-- ==============================================================================

-- 1. 원천 자산 시세 적재 테이블 (정제 마트)
CREATE TABLE IF NOT EXISTS mart_asset_daily_prices (
    asset_id VARCHAR(50) NOT NULL,
    symbol VARCHAR(20) NOT NULL,
    asset_name VARCHAR(100) NOT NULL,
    price_usd NUMERIC(18, 4) NOT NULL,
    market_cap_usd NUMERIC(24, 2),
    volume_24h_usd NUMERIC(24, 2),
    change_pct_24h NUMERIC(8, 4),
    batch_date DATE NOT NULL,
    ingested_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (symbol, batch_date)
);

-- 2. 파이프라인 감사 및 메트릭 기록 테이블 (Audit & DataOps)
CREATE TABLE IF NOT EXISTS pipeline_execution_audit (
    run_id VARCHAR(64) PRIMARY KEY,
    pipeline_name VARCHAR(100) NOT NULL,
    batch_date DATE NOT NULL,
    status VARCHAR(20) NOT NULL,
    total_fetched INT NOT NULL,
    valid_records INT NOT NULL,
    upserted_records INT NOT NULL,
    duration_ms INT NOT NULL,
    executed_by VARCHAR(50) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 인덱스 생성
CREATE INDEX IF NOT EXISTS idx_asset_prices_batch_date ON mart_asset_daily_prices(batch_date);
CREATE INDEX IF NOT EXISTS idx_audit_pipeline_status ON pipeline_execution_audit(status, created_at);
