# 📂 Week 21: End-to-End 하이브리드 아키텍처 설계 & 수집 레이어

---

## 1. 🎯 학습 목표
* 엔터프라이즈 데이터 플랫폼의 전체 데이터 흐름도(Architecture Diagram)를 정립합니다.
* 실시간(Kafka) 및 배치(Airflow/S3)가 결합된 하이브리드 수집(Ingestion) 레이어를 설계합니다.
* 비정형/계층형 JSON 데이터를 안전하게 수용할 수 있는 유연한 Landing Zone 스키마를 구성합니다.

---

## 2. 📖 핵심 아키텍처 다이어그램

```
┌─────────────────┐       ┌─────────────────┐
│ Realtime Events │       │  Batch CRM/POS  │
└────────┬────────┘       └────────┬────────┘
         │                         │
         ▼ (Kafka Producer)        ▼ (Airflow Python Ingestion)
┌─────────────────┐       ┌─────────────────┐
│  Kafka Cluster  │       │  S3 Raw Bucket  │
└────────┬────────┘       └────────┬────────┘
         │ (Spark Streaming)       │ (Snowflake / BigQuery COPY)
         ▼                         ▼
┌─────────────────┐       ┌─────────────────┐
│ Realtime Store  │       │  Cloud DW Lake  │
│ (Redis / NoSQL) │       │ (Medallion Mart)│
└─────────────────┘       └─────────────────┘
```

---

## 3. 💻 실전 예시 코드

### [유연한 JSON 수집을 위한 Landing Zone 스키마]
```sql
-- 원본 JSON을 그대로 보존하여 데이터 유실을 방지하는 Raw Landing 테이블
CREATE TABLE raw_landing.stream_events (
    event_id VARCHAR(64) PRIMARY KEY,
    event_type VARCHAR(50) NOT NULL,
    raw_payload JSONB NOT NULL,          -- PostgreSQL JSONB 또는 Snowflake VARIANT
    source_system VARCHAR(50) NOT NULL,
    ingested_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
```

---

## 4. 🛠️ 실습 과제
1. 본인의 최종 포트폴리오 주제(예: 글로벌 이커머스 로그 분석, 핀테크 실시간 FDS 등)를 선정하고 전체 아키텍처 다이어그램을 Draw.io 또는 Mermaid로 작성하세요.
2. 실시간 이벤트 수집기와 일별 배치 수집기를 모듈화하여 각각 Kafka와 S3로 적재되도록 연동하세요.

---

## 5. 🎯 기술 면접 & 실무 Q&A
* **Q: 데이터 엔지니어링에서 Raw Data를 Landing Zone에 원본 그대로(JSON/String) 보존해야 하는 이유는?**
  * **A:** 비즈니스 요구사항이나 변환 로직은 지속적으로 변경될 수 있습니다. 만약 수집 단계에서 데이터를 파싱하고 버리면, 나중에 새로운 컬럼이 필요하거나 버그를 수정할 때 과거 데이터를 복구할 수 없습니다. 따라서 원본 불변(Immutable) 원칙에 따라 Raw Data를 온전히 보존해야 재처리(Reprocessing)가 가능합니다.
