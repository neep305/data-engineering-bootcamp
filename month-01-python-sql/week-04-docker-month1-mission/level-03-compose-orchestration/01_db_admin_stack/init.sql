-- 초기 데이터 웨어하우스 스키마 및 샘플 데이터
CREATE TABLE IF NOT EXISTS server_metrics (
    metric_id SERIAL PRIMARY KEY,
    server_name VARCHAR(50) NOT NULL,
    cpu_usage_pct NUMERIC(5, 2) NOT NULL,
    memory_usage_pct NUMERIC(5, 2) NOT NULL,
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO server_metrics (server_name, cpu_usage_pct, memory_usage_pct)
VALUES 
    ('etl-worker-01', 45.2, 68.4),
    ('etl-worker-02', 82.1, 74.0),
    ('api-gateway-01', 18.5, 32.1);
