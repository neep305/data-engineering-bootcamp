-- Week 12 Level 1: Staging Table Schema DDL
CREATE TABLE IF NOT EXISTS stg_raw_transactions (
    txn_id VARCHAR(64) PRIMARY KEY,
    user_id VARCHAR(64) NOT NULL,
    amount NUMERIC(12, 2) NOT NULL,
    currency VARCHAR(10) NOT NULL,
    country VARCHAR(10) NOT NULL,
    txn_timestamp TIMESTAMP NOT NULL,
    _ingested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
