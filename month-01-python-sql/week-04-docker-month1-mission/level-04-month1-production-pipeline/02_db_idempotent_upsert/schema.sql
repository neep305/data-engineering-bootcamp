-- 파이프라인 데이터 및 감사 로그 스키마
CREATE TABLE IF NOT EXISTS asset_price_history (
    symbol VARCHAR(10) NOT NULL,
    trade_date DATE NOT NULL,
    close_price NUMERIC(15, 4) NOT NULL,
    volume_24h NUMERIC(20, 2) NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (symbol, trade_date)
);

CREATE TABLE IF NOT EXISTS pipeline_audit_logs (
    run_id VARCHAR(50) PRIMARY KEY,
    pipeline_name VARCHAR(100) NOT NULL,
    status VARCHAR(20) NOT NULL,
    total_records INT NOT NULL,
    inserted_records INT NOT NULL,
    updated_records INT NOT NULL,
    started_at TIMESTAMP NOT NULL,
    ended_at TIMESTAMP NOT NULL,
    error_message TEXT
);
