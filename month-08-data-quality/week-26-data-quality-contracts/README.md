# 📂 Week 26: [심화 트랙] 데이터 품질과 데이터 계약 (Data Quality & Data Contracts)

> **💡 학습 가이드**  
> Week 08 Level 3에서는 SQL + `assert`로 품질 규칙을 직접 만들었고, Week 11~12에서는 dbt 테스트와 신선도(freshness)를 다뤘습니다. 이번 주에는 이 조각들을 **하나의 품질 체계**로 묶습니다.  
> **pandera 데이터 계약(Level 1)** → **dbt 모델 계약 + 실패 훈련(Level 2)** → **격리(Quarantine)·알림·재처리(Level 3)** → **품질 게이트가 내장된 E2E 파이프라인(Level 4)** 순서로 진행합니다.  
> **모든 레벨은 로컬에서 실제로 실행됩니다.** pandera와 dbt-core + DuckDB를 사용하므로 Docker나 클라우드 계정이 필요 없습니다.

**선수 학습:** [Week 08 Level 3 품질 모니터링](../../month-02-modeling-airflow/week-08-batch-pipeline-mission/README.md), [Week 11 dbt](../../month-03-cloud-dw-dbt/week-11-modern-data-stack-dbt/README.md), [Week 12 Level 2~3](../../month-03-cloud-dw-dbt/week-12-cloud-elt-mission/README.md)  
**권장 시점:** Week 12(Month 3)를 마친 뒤 언제든. Month 4 이후 Spark/Kafka 파이프라인에도 같은 격리·알림 패턴을 적용할 수 있습니다.

---

## 🎯 학습 목표

1. 품질 규칙을 코드(assert)가 아닌 **선언형 계약(schema)** 으로 표현하고, 모든 실패를 한 번에 수집한다.
2. **계약(모양)** 과 **테스트(내용)** 와 **제약조건(DB 강제)** 의 차이를 실패 훈련으로 직접 확인한다.
3. 행 단위 실패와 배치 단위 실패를 구분해 **격리 · 진행 · 중단**을 결정하는 정책을 설계한다.
4. 알림 피로 없이 운영 가능한 **알림 정책(임계치, 중복 억제)** 과 **재처리(Replay)** 흐름을 만든다.

---

## ⚙️ 환경 설정

```bash
cd month-08-data-quality/week-26-data-quality-contracts

python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

* 검증 환경: Python 3.13, pandera 0.36, pandas 3.1, dbt-core 1.12.3, dbt-duckdb 1.11.0
* 각 레벨이 만드는 `*.duckdb`, `alerts_outbox.jsonl`, `target/`, `logs/` 는 학습용 산출물이며 `.gitignore`에 포함되어 있습니다.

### 실습 데이터 (`data/`)

| 파일 | 내용 | 기대 결과 |
| --- | --- | --- |
| `orders_2026-11-01_clean.csv` | 정상 주문 20행 | 전부 통과 |
| `orders_2026-11-02_dirty.csv` | 40행 중 8행 불량 (null, 음수 금액, `krw`/` usd ` 표기 오류, 잘못된 status, 중복 order_id, 형식 오류) | 8행 격리, 나머지 진행 |
| `orders_2026-11-03_schema_drift.csv` | `currency` 컬럼이 `currency_code` 로 이름이 바뀜 | 배치 전체 거부 |

데이터는 [`data/generate_batches.py`](./data/generate_batches.py)로 언제든 재생성할 수 있습니다 (seed 고정).

---

## 🗺️ 학습 로드맵 & 실습 구성

```
[공용 모듈: dq_common/]
  ├─ orders_contract.py               👉 주문 배치의 정식 데이터 계약 (pandera DataFrameModel)
  ├─ failure_report.py                👉 failure_cases → 규칙별 / 행별 리포트 변환
  └─ dbt_runner.py                    👉 실제 dbt CLI 호출 헬퍼

[Level 1: pandera 데이터 계약 (Schema Validation)]
  ├─ 01_pandera_schema_basics.py      👉 스키마 → 체크 추가 → lazy 검증 비교
  ├─ 02_contract_model_and_report.py  👉 클래스 기반 계약 + 교차 컬럼 규칙 + 품질 리포트
  └─ run.py

[Level 2: dbt 모델 계약 & 실패 훈련 (dbt Contracts) — REAL dbt CLI]
  ├─ models/ (stg_orders, fct_orders, fct_daily_revenue) + unit test + data tests
  ├─ 01_dbt_contract_build.py         👉 dbt build (unit test → contract → data test)
  ├─ 02_contract_failure_drills.py    👉 타입 변경 / 잘못된 값 / 음수 금액을 주입해 '실패하는지' 확인
  └─ run.py

[Level 3: 격리 · 알림 · 재처리 (Quarantine & Alerting)]
  ├─ 01_quarantine_router.py          👉 정상/격리 분리, 배치 거부, 멱등 적재 (DuckDB)
  ├─ 02_alert_policy.py               👉 OK/WARN/CRITICAL 정책, 서킷 브레이커, Slack 형식 알림 + 중복 억제
  ├─ 03_quarantine_replay.py          👉 안전한 자동 정규화 후 재검증 → 승격(promote)
  └─ run.py

[Level 4: 품질 게이트 E2E 파이프라인 (Production E2E)]
  ├─ scripts/dq_pipeline.py           👉 수집 → 게이트 → 정책 → 알림 → dbt build → 실행 로그
  ├─ dbt/                             👉 orders_clean 을 source로 하는 계약 마트
  └─ run_e2e_dq.sh                    👉 원클릭 E2E 검증 (재실행 멱등성 포함)
```

---

## 🟢 Level 1: pandera 데이터 계약
* 📄 [01_pandera_schema_basics.py](./level-01-pandera-validation/01_pandera_schema_basics.py)
* 📄 [02_contract_model_and_report.py](./level-01-pandera-validation/02_contract_model_and_report.py)
* 📄 [dq_common/orders_contract.py](./dq_common/orders_contract.py)
* 🚀 **실행 러너:** `python level-01-pandera-validation/run.py`

핵심 포인트
* `lazy=True` 는 첫 실패에서 멈추지 않고 모든 실패를 `failure_cases` 표로 모읍니다. 운영 로그와 격리 사유의 원천입니다.
* `Config.strict = True` 는 컬럼 추가·삭제·이름 변경을 잡아냅니다. 이런 실패는 특정 행이 아니라 **배치 전체**의 문제입니다 (`index` 가 비어 있음).
* `@pa.dataframe_check` 로 "통화와 국가가 일치" 같은 교차 컬럼 규칙을 표현합니다.

---

## 🟡 Level 2: dbt 모델 계약 & 실패 훈련
* 📄 [models/marts/_marts.yml](./level-02-dbt-contracts/models/marts/_marts.yml) — `contract: enforced: true` + 제약조건
* 📄 [models/staging/_staging.yml](./level-02-dbt-contracts/models/staging/_staging.yml) — data tests + unit test
* 📄 [02_contract_failure_drills.py](./level-02-dbt-contracts/02_contract_failure_drills.py)
* 🚀 **실행 러너:** `python level-02-dbt-contracts/run.py`  (dbt를 직접: `cd level-02-dbt-contracts && dbt build --profiles-dir .`)

| 장치 | 무엇을 보나 | 언제 실패하나 | 훈련 |
| --- | --- | --- | --- |
| **unit test** | 변환 **로직** (고정 입력 → 기대 출력) | 모델 빌드 전 | 환율 공식 변경 시 |
| **model contract** | 컬럼 이름 · 타입 · 개수 (**모양**) | 테이블 생성 전 | 훈련 1: `revenue_krw` 를 VARCHAR로 |
| **constraint** | DB가 강제하는 규칙 (not_null, check) | INSERT 시점 | 훈련 3: 음수 금액 |
| **data test** | 실제 데이터 **내용** | 빌드 후 | 훈련 2: `status='unknown'` |

> ⚠️ 제약조건 강제 여부는 플랫폼마다 다릅니다. DuckDB·PostgreSQL은 `check`를 강제하지만, Snowflake·BigQuery 등은 일부 제약을 메타데이터로만 저장합니다. 클라우드 DW에서는 data test를 함께 두세요.

---

## 🟠 Level 3: 격리 · 알림 · 재처리
* 📄 [01_quarantine_router.py](./level-03-quarantine-alerting/01_quarantine_router.py)
* 📄 [02_alert_policy.py](./level-03-quarantine-alerting/02_alert_policy.py)
* 📄 [03_quarantine_replay.py](./level-03-quarantine-alerting/03_quarantine_replay.py)
* 🚀 **실행 러너:** `python level-03-quarantine-alerting/run.py`

```
raw 배치 ─▶ [pandera 계약] ─┬─ 정상 행 ───────────▶ orders_clean ─▶ (Level 4: dbt)
                            ├─ 불량 행 + 사유 ────▶ orders_quarantine (review_status=open)
                            │                            └─ 03 재처리: 정규화 → 재검증 → 승격(replayed)
                            └─ 컬럼 구조 위반 ────▶ 배치 전체 격리 + CRITICAL + 서킷 OPEN
```

| 조건 | 심각도 | 동작 |
| --- | --- | --- |
| 격리율 0% | OK | 알림 없음, 진행 |
| 0% < 격리율 < `DQ_HALT_RATE`(기본 25%) | WARN | 알림, 정상 행만 진행 |
| 격리율 ≥ `DQ_HALT_RATE` 또는 스키마 위반 | CRITICAL | 알림, 파이프라인 중단 |

**Slack 알림 (선택):** 기본값은 로컬 `alerts_outbox.jsonl` 기록만 합니다. 본인 워크스페이스의 [Incoming Webhook](https://api.slack.com/messaging/webhooks) URL을 `DQ_SLACK_WEBHOOK_URL` 환경변수로 지정하면 WARN/CRITICAL 알림이 실제로 전송됩니다. 웹훅 URL은 비밀값이므로 코드나 커밋에 넣지 마세요.

---

## 🔴 Level 4: 품질 게이트 E2E 파이프라인
* 📄 [scripts/dq_pipeline.py](./level-04-production-e2e/scripts/dq_pipeline.py)
* 📁 [dbt/](./level-04-production-e2e/dbt)
* 🚀 **E2E 원클릭 검증:** `bash level-04-production-e2e/run_e2e_dq.sh`

이 스크립트는 **이 레벨 폴더 안의** `dq_e2e.duckdb`, `alerts_outbox.jsonl`, `dbt/target`, `dbt/logs` 만 지우고 새로 만듭니다. 3개 배치를 처리한 뒤 다음을 검증하고, 같은 과정을 한 번 더 실행해 재실행 시에도 결과와 알림 수가 같은지(멱등성) 확인합니다.

* 정상 배치 → OK, dbt 성공 / 불량 배치 → WARN, 8행 격리, dbt 성공 / 드리프트 배치 → CRITICAL, dbt 미실행
* 마트에는 거부된 배치가 반영되지 않음, `orders_clean` 중복 없음
* **행 유실 0**: 원본 행 수 = 정상 + 격리 (조용한 데이터 유실 방지)
* 알림은 WARN·CRITICAL 각 1건 (재실행해도 중복 없음)

모든 실행은 `dq_run_log` 테이블에 남습니다. 날짜별 격리율 추세를 조회해 보세요.

```sql
-- duckdb level-04-production-e2e/dq_e2e.duckdb
SELECT batch_id, severity, action, round(quarantine_rate * 100, 1) AS quarantine_pct, dbt_status
FROM dq_run_log ORDER BY run_at;
```

---

## 🧭 도구 선택 가이드: pandera vs Great Expectations vs dbt tests

| | pandera | Great Expectations (GX Core) | dbt tests / contracts |
| --- | --- | --- | --- |
| 검증 위치 | Python 데이터프레임 (적재 **전**) | 데이터프레임 · SQL DW · Spark | DW 안의 모델 (변환 **중/후**) |
| 강점 | 가볍고 코드 친화적, 타입 힌트 기반 | 풍부한 Expectation, Data Docs HTML 리포트 | 변환 계보와 함께 관리, 별도 런타임 불필요 |
| 약점 | 리포트 UI가 없음 | 설정 개념(Context, Suite, Checkpoint)이 많음 | 적재 전 원천 데이터는 못 막음 |
| 이번 주 사용 | Level 1, 3, 4 게이트 | 선택 과제 | Level 2, 4 마트 |

**가정:** 이번 주는 설치와 학습 부담이 적은 **pandera** 를 주 도구로 사용합니다. 팀에서 GX를 쓰고 있다면 아래 선택 과제로 같은 계약을 GX로 옮겨 보세요. 개념(계약, lazy 수집, 격리, 정책)은 도구와 무관하게 동일합니다.

---

## 🛠️ 실습 과제

1. **[Level 1 과제]** [orders_contract.py](./dq_common/orders_contract.py)에 "`refunded` 주문의 금액은 통화별 상한(KRW 1,000만 원, USD 7,000, JPY 100만 엔)을 넘을 수 없다" 규칙을 `@pa.dataframe_check` 로 추가하고, 불량 배치에서 몇 행이 추가로 걸리는지 확인하세요.
2. **[Level 2 과제]** `fct_daily_revenue` 에 `avg_order_krw` 컬럼을 추가하세요. `_marts.yml` 계약을 먼저 고치지 않으면 빌드가 어떻게 실패하는지 확인한 뒤, 계약을 수정해 통과시키세요. (계약 변경 = 소비자와의 약속 변경이라는 점을 PR 설명에 어떻게 쓸지도 적어 보세요.)
3. **[Level 3 과제]** [03_quarantine_replay.py](./level-03-quarantine-alerting/03_quarantine_replay.py)에 중복 order_id 처리 정책을 추가하세요. 예: "`order_ts` 가 더 늦은 행을 채택하고 나머지는 `discarded`" — 단, 이 결정을 누가 승인해야 하는지도 함께 고민하세요.
4. **[Level 4 종합 미션]** `data/` 에 직접 만든 네 번째 배치(예: 격리율 30%)를 추가하고 `python level-04-production-e2e/scripts/dq_pipeline.py --batch <파일>` 로 실행해 CRITICAL → HALT 가 되는지 확인하세요.
5. **[선택 과제: Great Expectations]** `pip install great_expectations` 후 Level 1의 계약을 GX Expectation Suite(`expect_column_values_to_not_be_null`, `expect_column_values_to_be_in_set`, `expect_column_values_to_be_unique` 등)로 옮기고, pandera 결과와 실패 건수가 같은지 비교하세요.

---

## 🎯 기술 면접 & 실무 Q&A

* **Q: 데이터 품질 검사에 실패한 행은 어떻게 처리하나요?**
  * **A:** 버리면 조용한 데이터 유실이 되고, 배치 전체를 실패시키면 정상 데이터까지 지연됩니다. 그래서 불량 행을 사유와 함께 **격리 테이블**에 보관하고 정상 행만 진행시키되, 격리율이 임계치를 넘거나 스키마 자체가 깨지면 **서킷 브레이커**로 파이프라인을 중단합니다. 격리 데이터는 안전한 정규화 규칙으로 재처리하거나 담당자가 검토하며, `원본 = 정상 + 격리` 대사(reconciliation)로 유실이 없음을 증명합니다.
* **Q: dbt 모델 계약과 dbt 테스트의 차이는 무엇인가요?**
  * **A:** 계약은 모델의 **모양**(컬럼 이름·타입·개수)을 테이블 생성 **전에** 확인해 하위 소비자를 깨뜨리는 변경을 막습니다. 테스트는 생성된 데이터의 **내용**(유일성, null, 허용값)을 생성 **후에** 확인합니다. 타입은 맞지만 값이 틀린 데이터는 계약을 통과하므로 둘을 함께 써야 합니다.
* **Q: 품질 알림이 너무 많아 아무도 안 본다면 어떻게 개선하겠습니까?**
  * **A:** 심각도를 나눠 행동이 필요한 경우에만 즉시 알림을 보내고(WARN/CRITICAL), 같은 배치·심각도의 알림은 중복 억제하며, 알림에 "어디를 보면 되는지"(격리 테이블 조회 쿼리, 주요 위반 규칙)를 포함합니다. 임계치는 실행 로그의 격리율 추세를 보고 조정합니다.
