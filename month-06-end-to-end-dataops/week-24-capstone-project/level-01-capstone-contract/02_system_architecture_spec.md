# 🏗️ Capstone System Architecture Specification

## 1. End-to-End Enterprise Architecture Diagram

```
[Producers: Web / App / IoT]
            │
            ▼ (JSON over HTTPS)
[Ingestion: Apache Kafka KRaft] ─── (Topic: raw_events)
            │
    ┌───────┴────────────────────────┐
    ▼ (Real-time Streaming)          ▼ (Micro-batch / S3 Dump)
[Spark Structured Streaming]     [Amazon S3 Raw Data Lake]
    │ (Low Latency Fraud/Window)     │ (Airflow Daily Batch)
    ▼                                ▼
[Bronze Table: Raw Ingest]       [Bronze Table: S3 Parquet]
    │                                │
    ▼ (Cleaning & Deduplication)     ▼ (dbt / Spark Batch Core)
[Silver Table: Curated Orders] ◄─────┘
    │
    ▼ (Dimensional Aggregations & RFM Business Logic)
[Gold Table: Executive Business Mart & Customer Analytics]
    │
    ├─► [BI Dashboard: Apache Superset / Metabase / Tableau]
    ├─► [Downstream ML Feature Store: Feast]
    └─► [Real-time Reverse ETL: Redis / CRM Notification]
```

## 2. Service SLA & SLO Targets
* **Real-time Stream SLA**: < 1.0s End-to-End Latency
* **Batch Mart Freshness**: T+1 Daily 02:00 KST
* **Data Quality Gate**: Null Rate < 0.01%, Duplicate Rate 0.00%
