# 📂 Week 25: [심화 엔터프라이즈 프로젝트] Cloud Historical & Incremental 배치 파이프라인 (Cloud Batch Engineering)

> **💡 학습 가이드**  
> 클라우드 스토리지(S3 / Data Lake) 및 클라우드 DW 환경에서 **과거 대용량 데이터(Historical Data / Initial Bulk Load)**와 **일별/시간별 변경 증분 데이터(Incremental Data / Delta Upsert)**를 분리 및 통합 적재하는 실전 엔터프라이즈 배치 파이프라인을 구축합니다.  
> 특히 데이터 파이프라인의 핵심 신뢰성을 검증하는 **6대 핵심 테스트 시나리오(Test Scenarios)**를 설계하고, 원클릭 자동화 검증 환경을 완성합니다.  
> 본 프로젝트는 **워터마크 상태 관리 및 모의 데이터 생성(Level 1)**부터 **Historical 벌크 로더 & Incremental Upsert 엔진(Level 2)**, **6대 테스트 시나리오 슈트 & Data Quality Gate(Level 3)**, **프로덕션 마스터 배치 파이프라인 & E2E 자동화(Level 4)**까지 단계별로 체계화되어 있습니다.

---

## 🗺️ 학습 로드맵 & 실습 구성

```
[Level 1: 데이터 소스 및 계약/워터마크 설계 (Ingestion Design & State)]
  ├─ 01_watermark_state_manager.py     👉 증분 추적을 위한 High-Watermark State Store 관리 모듈
  ├─ 02_dataset_generator.py           👉 Historical, Incremental, Late-Data, Drift 모의 생성기
  └─ run.py                            👉 Level 1 통합 실행 러너

[Level 2: Historical vs Incremental 적재 엔진 (Batch Engines)]
  ├─ 01_historical_bulk_loader.py      👉 과거 데이터 일괄 적재, 파티션 벌크 인서트 & 체크섬 엔진
  ├─ 02_incremental_upsert_loader.py   👉 워터마크 기반 변경분 MERGE/UPSERT & 지연 데이터 멱등 처리
  └─ run.py                            👉 Level 2 통합 실행 러너

[Level 3: 6대 통합 테스트 시나리오 슈트 (Test Scenarios & Quality)]
  ├─ 01_pipeline_test_suite.py         👉 6대 핵심 테스트 시나리오 자동화 검증 슈트
  ├─ 02_data_quality_gate.py           👉 스키마 계약 검증, 이상치 감지 및 DLQ 격리 엔진
  └─ run.py                            👉 Level 3 통합 실행 러너

[Level 4: 프로덕션 E2E 클라우드 배치 프로젝트 (Production E2E)]
  ├─ scripts/cloud_batch_master_pipeline.py 👉 CLI 모드(--mode historical|incremental|backfill) 지원 마스터 오케스트레이터
  ├─ docker-compose.yml                👉 LocalStack(S3) & Cloud DW(PostgreSQL) 모의 인프라
  └─ test_e2e_scenarios.sh             👉 6대 시나리오 원클릭 E2E 자동화 검증 스크립트
```

---

## 🟢 Level 1: 데이터 소스 및 계약/워터마크 설계
* 📄 [01_watermark_state_manager.py](./level-01-ingestion-design/01_watermark_state_manager.py)
* 📄 [02_dataset_generator.py](./level-01-ingestion-design/02_dataset_generator.py)
* 🚀 **실행 러너:** `python level-01-ingestion-design/run.py`

---

## 🟡 Level 2: Historical vs Incremental 적재 엔진
* 📄 [01_historical_bulk_loader.py](./level-02-batch-engine/01_historical_bulk_loader.py)
* 📄 [02_incremental_upsert_loader.py](./level-02-batch-engine/02_incremental_upsert_loader.py)
* 🚀 **실행 러너:** `python level-02-batch-engine/run.py`

---

## 🟠 Level 3: 6대 통합 테스트 시나리오 슈트
* 📄 [01_pipeline_test_suite.py](./level-03-test-scenarios/01_pipeline_test_suite.py)
* 📄 [02_data_quality_gate.py](./level-03-test-scenarios/02_data_quality_gate.py)
* 🚀 **실행 러너:** `python level-03-test-scenarios/run.py`

---

## 🔴 Level 4: 프로덕션 E2E 클라우드 배치 프로젝트
* 📁 [level-04-production-e2e](./level-04-production-e2e)
* 📄 [cloud_batch_master_pipeline.py](./level-04-production-e2e/scripts/cloud_batch_master_pipeline.py)
* 🚀 **E2E 원클릭 검증:** `bash level-04-production-e2e/test_e2e_scenarios.sh`

---

## 🧪 6대 핵심 테스트 시나리오 상세

| 시나리오 번호 | 테스트 명칭 | 목적 및 검증 항목 | 합격 기준 (Assertion) |
| :--- | :--- | :--- | :--- |
| **Scenario 1** | **Historical Full-Load Baseline** | 초기 대규모 과거 데이터 벌크 인제스천 및 기준 워터마크 확립 | 1,000건 전량 적재, 무결성 체크섬 생성, 2025년 기준 워터마크 등록 |
| **Scenario 2** | **Standard Incremental Ingestion** | 최신 증분(신규 Insert 80건 + 변경 Update 20건) 적재 및 워터마크 전진 | 총 DW 1,080건 확인, REFUNDED 상태 20건 정상 반영, 워터마크 전진 |
| **Scenario 3** | **Late-Arriving & Out-of-Order Data** | 과거 타임스탬프를 가진 지연 데이터 유입 시 파티션 적재 및 워터마크 보존 | 지연 30건 적재, DW 총 1,110건, 워터마크 불변(No Regression) |
| **Scenario 4** | **Backfill Idempotency & Re-run** | 동일 과거 구간 백필 재실행 시 데이터 중복 방지 및 멱등성 검증 | 재실행 전/후 DW 건수 동일(1,110건), 최신 갱신 레코드 보존 |
| **Scenario 5** | **Schema Drift & DLQ Isolation** | 스키마 계약 위반 및 오염 데이터 유입 시 안전 격리 | 비정상 3건 DLQ 격리, 정상 10건만 선별 적재 (DW 1,120건) |
| **Scenario 6** | **Crash & Recovery Consistency** | 인제스천 중간 장애 발생 시 트랜잭션 롤백 및 상태 일관성 검증 | 오염 레코드 미생성(Rollback), 워터마크 상태 보존 |

---

## 🛠️ 실습 과제

1. **[Level 1 과제]** [01_watermark_state_manager.py](./level-01-ingestion-design/01_watermark_state_manager.py)에 파이프라인별 실행 이력(Execution Run History) 로깅 테이블을 추가하세요.
2. **[Level 2 과제]** [02_incremental_upsert_loader.py](./level-02-batch-engine/02_incremental_upsert_loader.py)에 논리적 삭제(Soft Delete, `is_deleted = TRUE`) 플래그 처리 로직을 확장하세요.
3. **[Level 3 과제]** [02_data_quality_gate.py](./level-03-test-scenarios/02_data_quality_gate.py)에 이메일 및 전화번호 PII 마스킹 룰을 추가하세요.
4. **[Level 4 종합 미션]** [test_e2e_scenarios.sh](./level-04-production-e2e/test_e2e_scenarios.sh)를 실행하여 6대 시나리오 전체 통과 로그를 확인하세요.

---

## 🎯 기술 면접 & 실무 Q&A

* **Q: Historical 대용량 적재와 일별 Incremental 적재 시 아키텍처 및 튜닝 전략의 핵심 차이는 무엇인가요?**
  * **A:** 
    1. **Historical 대용량 적재**: 인덱스와 외래키 제약조건을 임시 비활성화하거나 파티션 스왑(Partition Swap) 방식을 사용하여 **쓰기 처리량(Throughput)**을 극대화합니다. 대용량 파일 분할(Chunking)과 멀티스레드/분산 Spark 벌크 카피를 적용합니다.
    2. **Incremental 적재**: 인덱스를 적극 활용한 **MERGE/UPSERT**를 수행하여 대상 파티션만 선별(Partition Pruning) 갱신합니다. 또한 High-Watermark 추적을 통해 최소한의 변경분(Delta)만 스캔함으로써 DW 컴퓨팅 비용과 실행 시간을 절감합니다.

* **Q: 지연 도착(Late-Arriving) 데이터가 유입될 때 High-Watermark가 오염되는 것을 어떻게 방지하나요?**
  * **A:** 파이프라인의 High-Watermark는 데이터의 **이벤트 발생 시각(`event_timestamp`) 또는 최종 수정 시각(`updated_at`)의 상한선(`MAX`)**으로 관리됩니다. 지연 유입된 레코드의 시각이 현재 등록된 High-Watermark보다 작거나 같으면 해당 레코드는 타겟 DW 파티션에 MERGE하되, **글로벌 High-Watermark는 과거 시점으로 후퇴(Regression)시키지 않고 기존 상태를 유지**함으로써 다음 증분 배치가 정상적으로 최신 데이터를 이어받도록 보장합니다.
