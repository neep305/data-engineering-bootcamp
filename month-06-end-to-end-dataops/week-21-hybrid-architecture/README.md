# 📂 Week 21: 하이브리드 파이프라인 아키텍처 (Hybrid Pipeline Architecture)

> **💡 학습 가이드**  
> 대규모 엔터프라이즈 환경에서 **실시간 스트리밍(Kafka + Spark Structured Streaming)**과 **대용량 정밀 배치(S3 + Airflow + Spark/dbt)**를 유기적으로 결합하는 **하이브리드(Lambda/Kappa/Medallion) 데이터 아키텍처**를 설계하고 구현합니다.  
> 본 가이드는 **데이터 계약(Data Contract) & 이벤트 라우터(Level 1)**부터 **스피드 레이어 + 배치 레이어 서빙 뷰 병합(Level 2)**, **배치 확정 시 스피드 상태 보정(Reconciliation - Level 3)**, **무중단 백필(Backfill) 조율 및 E2E 오케스트레이션(Level 4)**까지 단계별로 체계화되어 있습니다.  
> **모든 레벨에는 실제 동작하는 독립 실행형 파이썬 스크립트 및 통합 검증 러너가 제공됩니다.**

---

## 🗺️ 학습 로드맵 & 실습 구성

```
[Level 1: 데이터 계약 & 이벤트 라우팅 (Event Router)]
  ├─ 01_event_schema_contract.json  👉 JSON Schema 기반 엔터프라이즈 데이터 계약
  ├─ 02_hybrid_event_router.py       👉 실시간 토픽 vs S3 스테이징 이원화 라우터
  └─ 03_router_runner.py             👉 Level 1 통합 실행 러너

[Level 2: 스피드 + 배치 레이어 서빙 (Hybrid Serving)]
  ├─ 01_speed_layer_view.py          👉 최근 15분 실시간 스트리밍 핫(Hot) 데이터 뷰
  ├─ 02_batch_layer_compaction.py    👉 정제 완료된 불변 배치 콜드(Cold) 마스터 테이블
  └─ 03_hybrid_merge_runner.py       👉 UNION ALL 기반 하이브리드 통합 서빙 뷰

[Level 3: 정합성 보정 & 서빙 캐시 (Reconciliation & Serving)]
  ├─ 01_realtime_serving_layer.py    👉 Redis/메모리 기반 초저지연 서빙 레이어 캐시
  ├─ 02_reconciliation_engine.py     👉 배치 완료 시 스피드 레이어 중복 데이터 만료 정리
  └─ 03_reconciliation_runner.py     👉 Level 3 통합 실행 러너

[Level 4: E2E 오케스트레이션 & 백필 조율 (Orchestration & Backfill)]
  ├─ 01_e2e_hybrid_pipeline.py       👉 Airflow + Kafka + Spark 통합 오케스트레이터
  ├─ 02_backfill_stream_coordination.py 👉 과거 데이터 백필 시 실시간 스트림 무간섭 조율
  └─ 03_hybrid_master_runner.py      👉 Week 21 전체 실습 마스터 검증 러너
```

---

## 🟢 Level 1: 데이터 계약 & 이벤트 라우팅
* 📄 [01_event_schema_contract.json](./level-01-event-router/01_event_schema_contract.json)
* 📄 [02_hybrid_event_router.py](./level-01-event-router/02_hybrid_event_router.py)
* 🚀 **실행 러너:** `python level-01-event-router/03_router_runner.py`

---

## 🟡 Level 2: 스피드 + 배치 레이어 서빙
* 📄 [01_speed_layer_view.py](./level-02-speed-batch-merge/01_speed_layer_view.py)
* 📄 [02_batch_layer_compaction.py](./level-02-speed-batch-merge/02_batch_layer_compaction.py)
* 🚀 **실행 러너:** `python level-02-speed-batch-merge/03_hybrid_merge_runner.py`

---

## 🟠 Level 3: 정합성 보정 & 서빙 캐시
* 📄 [01_realtime_serving_layer.py](./level-03-reconciliation/01_realtime_serving_layer.py)
* 📄 [02_reconciliation_engine.py](./level-03-reconciliation/02_reconciliation_engine.py)
* 🚀 **실행 러너:** `python level-03-reconciliation/03_reconciliation_runner.py`

---

## 🔴 Level 4: E2E 오케스트레이션 & 백필 조율
* 📄 [01_e2e_hybrid_pipeline.py](./level-04-hybrid-master/01_e2e_hybrid_pipeline.py)
* 📄 [02_backfill_stream_coordination.py](./level-04-hybrid-master/02_backfill_stream_coordination.py)
* 📄 [03_hybrid_master_runner.py](./level-04-hybrid-master/03_hybrid_master_runner.py)
* 🚀 **통합 실행:** `python level-04-hybrid-master/03_hybrid_master_runner.py`

---

## 🛠️ 실습 과제

1. **[Level 1 과제]** [02_hybrid_event_router.py](./level-01-event-router/02_hybrid_event_router.py)에 마케팅 캠페인 클릭 이벤트(`CAMPAIGN_CLICK`)를 실시간 스피드 레이어로 라우팅하는 규칙을 추가하세요.
2. **[Level 2 과제]** [03_hybrid_merge_runner.py](./level-02-speed-batch-merge/03_hybrid_merge_runner.py)에서 스피드 레이어와 배치 레이어에 동일한 주문 건이 중복 존재할 때 최신 상태를 유지하는 Deduplication 쿼리를 작성하세요.
3. **[Level 3 과제]** [02_reconciliation_engine.py](./level-03-reconciliation/02_reconciliation_engine.py)에서 배치 적재 실패 시 스피드 레이어의 데이터를 삭제하지 않고 유지하는 롤백 가드를 추가하세요.
4. **[Level 4 과제]** [02_backfill_stream_coordination.py](./level-04-hybrid-master/02_backfill_stream_coordination.py)를 실행하여 대규모 백필 작업이 실시간 스트리밍 처리를 차단하지 않는 원리를 정리하세요.

---

## 🎯 기술 면접 & 실무 Q&A

* **Q: 데이터 엔지니어링에서 하이브리드(배치+스트리밍) 아키텍처 구축 시 가장 빈번하게 발생하는 '데이터 중복(Double Counting)' 문제를 해결하는 방법은?**
  * **A:** 자정(00:00)에 배치 작업이 실행되어 어제 일자의 데이터를 정식 마스터 테이블로 집계할 때, 아직 스피드 레이어의 실시간 큐/인메모리 스토어에 어제 일자의 데이터가 남아있다면 서빙 뷰에서 동일 데이터가 2번 더해지는 중복 집계가 발생합니다. 이를 방지하기 위해 **1) 배치 파이프라인 완료 시 해당 배치의 마감 시점(Cut-off Timestamp) 이전의 실시간 데이터를 원자적으로 만료(Purge)시키는 Reconciliation Engine**, **2) 고유 이벤트 ID(`event_id`) 기반의 멱등적 `MERGE INTO` / Deduplication**, **3) 타임스탬프 조건을 엄격히 분할한 동적 파티션 뷰 교체** 기법을 적용합니다.
