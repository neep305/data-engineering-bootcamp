# 🚀 데이터 엔지니어 6개월 마스터 커리큘럼 로드맵

엔터프라이즈 실무 기술(Python, SQL, Airflow, Cloud DW, dbt, Spark, Kafka, Structured Streaming, Delta Lake/Iceberg, DataOps) 및 테크 기업 채용 요구사항을 완벽히 결합한 **24주차(6개월) 실전 커리큘럼**입니다. 각 주차는 **4단계(Level 1~4)의 체계적 이론과 12개의 실제 실행 가능한 파이썬/SQL/IaC 실습 코드**, 종합 미션 및 기술 면접 Q&A로 구성되어 있습니다.

---

## 📂 전체 커리큘럼 바로가기

### [Month 1: 기초 및 파이프라인 엔진 (Python, SQL & Infra)](./month-01-python-sql)
* [Week 01: 고급 SQL & 쿼리 최적화](./month-01-python-sql/week-01-advanced-sql/README.md) - Window Functions, 실행 계획(EXPLAIN), 결정론적 중복 제거
* [Week 02: Data Engineering용 Python](./month-01-python-sql/week-02-advanced-python/README.md) - OOP 모듈화, Exponential Backoff & Retry, 메모리 청킹(Chunking)
* [Week 03: Linux, Bash Scripting & Git](./month-01-python-sql/week-03-linux-bash-git/README.md) - `set -euo pipefail`, DB 백업/S3 이관 스크립트, Cron
* [Week 04: Docker Containerization & Month 1 미션](./month-01-python-sql/week-04-docker-month1-mission/README.md) - Multi-stage Build, Docker Compose, API 수집 파이프라인

---

### [Month 2: 데이터 모델링 & 배치 오케스트레이션](./month-02-modeling-airflow)
* [Week 05: 차원 모델링 (Dimensional Modeling & SCD)](./month-02-modeling-airflow/week-05-dimensional-modeling-scd/README.md) - 스타 스키마, 대리키(Surrogate Key), SCD Type 1/2/3
* [Week 06: Apache Airflow Core Concepts](./month-02-modeling-airflow/week-06-airflow-core/README.md) - Airflow 아키텍처, Taskflow API(`@dag`, `@task`), 의존성 제어
* [Week 07: Airflow Advanced & Production Practices](./month-02-modeling-airflow/week-07-airflow-advanced/README.md) - XCom Claim Check Pattern, SLA 및 Slack 실패 알림 모듈
* [Week 08: 배치 파이프라인 구축 & Month 2 미션](./month-02-modeling-airflow/week-08-batch-pipeline-mission/README.md) - 멱등성(Idempotency), 파티션 교체 패턴, End-to-End 배치 DAG

---

### [Month 3: 클라우드 & 대용량 데이터 웨어하우스 (Modern Data Stack)](./month-03-cloud-dw-dbt)
* [Week 09: Cloud Infrastructure & Storage (AWS S3 & IAM)](./month-03-cloud-dw-dbt/week-09-aws-storage-iam/README.md) - 최소 권한 IAM Role, S3 Lifecycle 정책, Boto3 Multipart Upload
* [Week 10: Cloud Data Warehouse (Snowflake / BigQuery)](./month-03-cloud-dw-dbt/week-10-cloud-data-warehouse/README.md) - MPP 아키텍처, 벌크 로딩(`COPY INTO`), 파티션/클러스터링 프루닝
* [Week 11: Modern Data Stack - dbt (Data Build Tool)](./month-03-cloud-dw-dbt/week-11-modern-data-stack-dbt/README.md) - Staging/Intermediate/Marts 모델 계층화, Incremental Model, Data Tests
* [Week 12: Cloud ELT 파이프라인 & Month 3 미션](./month-03-cloud-dw-dbt/week-12-cloud-elt-mission/README.md) - S3 -> DW -> dbt 모델링 및 Lineage, Data Quality 파이프라인

---

### [Month 4: 대용량 분산 처리 (Big Data Processing)](./month-04-spark-distributed-processing)
* [Week 13: 분산 컴퓨팅 기초 & Spark RDD 아키텍처](./month-04-spark-distributed-processing/week-13-spark-architecture-rdd/README.md) - Driver/Executor, Narrow vs Wide Dependency, Shuffling 원리, Catalyst
* [Week 14: PySpark DataFrame API & Window Functions](./month-04-spark-distributed-processing/week-14-pyspark-dataframe-window/README.md) - DataFrame 변환, Window 순위/누적 집계, Nested JSON, Pandas UDF
* [Week 15: Spark 튜닝 & 성능 최적화](./month-04-spark-distributed-processing/week-15-spark-performance-tuning/README.md) - Data Skew 진단, Salting 기법, Broadcast Hash Join, Bucketing, AQE & DPP
* [Week 16: 대용량 분산 처리 & Month 4 종합 미션](./month-04-spark-distributed-processing/week-16-spark-batch-mission/README.md) - 대규모 분산 파티션 수집, Broadcast Join RFM 마트, PyDeequ 품질 검증

---

### [Month 5: 스트리밍 & 실시간 처리 (Streaming & Messaging)](./month-05-streaming-kafka)
* [Week 17: Apache Kafka 분산 아키텍처 & 클러스터 내부](./month-05-streaming-kafka/week-17-kafka-internals/README.md) - Broker, Topic, ISR 복제 모델, 무유실(acks=all) 설정, Cooperative Rebalance, Schema Registry
* [Week 18: Python 기반 Kafka 파이프라인 구축](./month-05-streaming-kafka/week-18-kafka-python-pipelines/README.md) - 비동기 Producer, 수동 오프셋 커밋 Consumer, 멱등성 & 트랜잭션, DLQ 독약 메시지 격리
* [Week 19: Spark Structured Streaming 실시간 처리](./month-05-streaming-kafka/week-19-spark-structured-streaming/README.md) - Micro-batch & Output Modes, 텀블링 윈도우, Watermarking, RocksDB State Store, Exactly-Once 싱크
* [Week 20: 실시간 스트리밍 파이프라인 & Month 5 종합 미션](./month-05-streaming-kafka/week-20-streaming-pipeline-mission/README.md) - 초저지연 이벤트 스트림, 실시간 Fraud 탐지 & 슬라이딩 윈도우, Lakehouse 스트리밍 싱크

---

### [Month 6: End-to-End 프로젝트 & DataOps / 포트폴리오](./month-06-end-to-end-dataops)
* [Week 21: 하이브리드 파이프라인 아키텍처](./month-06-end-to-end-dataops/week-21-hybrid-architecture/README.md) - 데이터 계약(Data Contract), Speed + Batch 레이어 서빙 뷰 병합, Reconciliation 보정
* [Week 22: 오픈 테이블 포맷 및 데이터 레이크하우스 거버넌스](./month-06-end-to-end-dataops/week-22-lakehouse-governance/README.md) - Delta Lake / Iceberg ACID 트랜잭션, Schema Evolution, Time Travel, File Compaction (OPTIMIZE & Z-Order), OpenLineage & PII
* [Week 23: DataOps, CI/CD 자동화 및 코드형 인프라](./month-06-end-to-end-dataops/week-23-dataops-cicd/README.md) - Terraform IaC, GitHub Actions CI/CD 파이프라인, Data Observability, Blue-Green 뷰 스왑 무중단 배포 & 롤백
* [Week 24: 최종 캡스톤 프로젝트 & 기술 인터뷰 완성](./month-06-end-to-end-dataops/week-24-capstone-project/README.md) - Bronze-Silver-Gold 메달리온 아키텍처 E2E 플랫폼, SLA 벤치마크, 이력서 포트폴리오 템플릿 & 실전 기술 면접 10제

---

### [Month 7: 심화 프로젝트 트랙 (Enterprise Cloud Batch Pipeline)](./month-07-cloud-batch-pipeline)
* [Week 25: Cloud Historical & Incremental 배치 파이프라인](./month-07-cloud-batch-pipeline/week-25-historical-incremental-pipeline/README.md) - Historical 벌크 로딩, High-Watermark 증분 Upsert/Merge, 지연 도착(Late-Arriving) 처리, Backfill 멱등성 및 6대 핵심 테스트 시나리오 자동화