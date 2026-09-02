# 🟠 Level 3: 데이터 파이프라인 & 멱등성 (Pipeline Idempotency)

> **핵심 주제:** 배치 파이프라인 멱등성(Idempotency), `ON CONFLICT DO UPDATE`(PostgreSQL UPSERT), SCD Type 2(Slowly Changing Dimension Type 2) 이력 관리, 원자적 파티션 교체(Atomic Partition Swap) 및 사전 데이터 품질 감사(DQ Audit)

---

## 📚 학습 개요 (Introduction)

### 이 레벨에서 배우는 것

Level 1~2가 **분석 SQL** (데이터를 읽고 집계하는 것)에 집중했다면, Level 3은 **데이터 엔지니어링의 핵심인 데이터 적재(Write) 패턴**을 다룹니다. 데이터 파이프라인에서 가장 까다로운 문제는 "데이터를 얼마나 정확하고 안전하게 쓸 수 있는가"입니다.

| 패턴 | 해결하는 문제 | 실무 시나리오 |
|------|-------------|-------------|
| **멱등적 UPSERT** | "파이프라인이 2번 실행돼도 데이터가 중복되지 않을까?" | Airflow 재시도, Kafka 중복 메시지 |
| **SCD Type 2** | "고객 등급이 바뀌었을 때 과거 이력은 어떻게 보존하지?" | 차원 테이블 이력 추적, 데이터 감사 |
| **원자적 파티션 교체** | "적재 중 에러가 나면 반쯤 쓰인 데이터가 남지 않을까?" | 일별 매출 마트 갱신, DQ 검증 |

### 왜 멱등성이 중요한가?

> **멱등성(Idempotency):** 동일한 연산을 여러 번 수행해도 결과가 한 번 수행한 것과 동일한 성질

실무에서 배치 파이프라인은 다양한 이유로 **재실행**됩니다:

```
                    ┌─ 네트워크 타임아웃 → Airflow 자동 재시도
파이프라인 실행 ─────┼─ 상위 태스크 실패 → 전체 DAG 재실행
                    ├─ 데이터 오류 발견 → 수동 백필(Backfill)
                    └─ 스케줄러 중복 트리거 → 동시 실행
```

멱등하지 않은 파이프라인은 재실행할 때마다 **데이터 중복**, **PK 충돌 에러**, **집계 수치 왜곡**이 발생합니다. 멱등성은 데이터 엔지니어가 반드시 보장해야 할 기본 원칙입니다.

---

## 🧠 핵심 개념 해설 (Concept Guide)

### 1. UPSERT — `INSERT … ON CONFLICT DO UPDATE`

#### UPSERT란?

**INSERT** + **UPDATE**의 합성어입니다. "행이 없으면 삽입, 이미 있으면 갱신"하는 원자적 연산으로, 멱등적 데이터 적재의 가장 기본적인 빌딩 블록입니다.

#### PostgreSQL 문법

```sql
INSERT INTO dim_customers (customer_id, customer_name, email, city)
SELECT customer_id, customer_name, email, city
FROM staging_customers
ON CONFLICT (customer_id) DO UPDATE SET
    customer_name = EXCLUDED.customer_name,
    email         = EXCLUDED.email,
    city          = EXCLUDED.city,
    updated_at    = CURRENT_TIMESTAMP;
```

> **`EXCLUDED`**: `ON CONFLICT` 절에서 충돌을 일으킨 **인입 데이터(새 행)** 를 참조하는 특수 테이블. 즉 `EXCLUDED.email`은 "새로 들어온 이메일 값"입니다.

#### DBMS별 UPSERT 문법 비교

| DBMS | 문법 |
|------|------|
| **PostgreSQL** | `INSERT … ON CONFLICT (pk) DO UPDATE SET …` |
| **MySQL** | `INSERT … ON DUPLICATE KEY UPDATE …` |
| **Snowflake / BigQuery** | `MERGE INTO target USING source ON … WHEN MATCHED THEN UPDATE WHEN NOT MATCHED THEN INSERT` |
| **SQLite** | `INSERT … ON CONFLICT (pk) DO UPDATE SET …` (PostgreSQL과 동일) |

---

### 2. SCD Type 2 — 느리게 변화하는 차원 이력 관리

#### SCD(Slowly Changing Dimension)이란?

데이터 웨어하우스의 **차원 테이블**(고객, 상품, 조직 등)에서 속성 값이 변경될 때 이를 처리하는 전략입니다.

| 유형 | 전략 | 이력 보존 | 예시 |
|------|------|-----------|------|
| **Type 0** | 변경 안 함 | ✅ 최초 상태 고정 | 생년월일 |
| **Type 1** | 덮어쓰기 | ❌ 과거 이력 소실 | 이메일 주소 변경 |
| **Type 2** | 신규 버전 행 삽입 | ✅ 모든 이력 보존 | 멤버십 등급, 거주지 |
| **Type 3** | 이전 값 컬럼 추가 | △ 직전 1건만 | 이전 부서명 |

#### SCD Type 2 동작 원리

```
[변경 전] dim_user_scd2
┌──────────┬──────┬────────┬─────────────┬─────────────┬────────────┐
│ user_id  │ tier │ address│ start_date  │ end_date    │ is_current │
├──────────┼──────┼────────┼─────────────┼─────────────┼────────────┤
│ u_001    │ Gold │ Seoul  │ 2026-01-01  │ 9999-12-31  │ 1 (활성)   │
└──────────┴──────┴────────┴─────────────┴─────────────┴────────────┘

[변경 적용] tier가 Gold → VIP로 변경
┌──────────┬──────┬────────┬─────────────┬─────────────┬────────────┐
│ user_id  │ tier │ address│ start_date  │ end_date    │ is_current │
├──────────┼──────┼────────┼─────────────┼─────────────┼────────────┤
│ u_001    │ Gold │ Seoul  │ 2026-01-01  │ 2026-08-30  │ 0 (만료)   │  ← 기존 행 닫기
│ u_001    │ VIP  │ Seoul  │ 2026-08-30  │ 9999-12-31  │ 1 (활성)   │  ← 새 버전 삽입
└──────────┴──────┴────────┴─────────────┴─────────────┴────────────┘
```

#### SQL 처리 2단계

```sql
-- Step 1: 기존 활성 행 만료 처리
UPDATE dim_user_scd2
SET end_date = '2026-08-30', is_current = 0
WHERE is_current = 1
  AND user_id IN (SELECT user_id FROM staging_user_updates WHERE tier 또는 address 변경됨);

-- Step 2: 새 버전 행 삽입
INSERT INTO dim_user_scd2 (user_id, tier, address, start_date, end_date, is_current)
SELECT user_id, new_tier, new_address, '2026-08-30', '9999-12-31', 1
FROM staging_user_updates;
```

> **`9999-12-31 23:59:59`**: 현재 활성 중인 행의 종료일을 의미합니다. 이 "원대한 미래 날짜(Far Future Date)" 패턴은 `WHERE end_date > NOW()` 또는 `WHERE is_current = 1`로 현재 유효 행을 쉽게 필터링할 수 있게 합니다.

---

### 3. 원자적 파티션 교체 (Atomic Partition Swap)

#### 왜 필요한가?

프로덕션 마트 테이블에 데이터를 직접 `INSERT`하면:

| 문제 | 원인 |
|------|------|
| 재실행 시 중복 | 이전 실행 데이터가 남아있는 상태에서 추가 삽입 |
| 반쯤 적재된 상태 노출 | 적재 도중 에러 시 일부 행만 삽입됨 |
| 불량 데이터 유입 | 검증 없이 바로 마트에 쓰기 |

#### 해결: DELETE-then-INSERT 패턴

```sql
BEGIN;  -- 트랜잭션 시작

-- DQ 감사: 불량 데이터가 0건인지 확인
SELECT COUNT(*) FROM staging WHERE order_amount IS NULL OR order_amount <= 0;

-- 기존 파티션 제거 (멱등성 보장)
DELETE FROM mart_daily_sales WHERE batch_date = '2026-08-30';

-- 검증된 데이터 삽입
INSERT INTO mart_daily_sales (batch_date, store_id, total_orders, total_amount)
SELECT '2026-08-30', store_id, COUNT(*), SUM(order_amount)
FROM staging_daily_sales
WHERE batch_date = '2026-08-30'
GROUP BY store_id;

COMMIT;  -- 원자적 커밋 — 모든 변경이 한 번에 적용
```

> **핵심:** `DELETE + INSERT`를 **하나의 트랜잭션(`BEGIN … COMMIT`)** 안에 묶으면, 에러 발생 시 전부 롤백되므로 "반쯤 적재된 상태"가 절대 발생하지 않습니다. 이것이 **원자성(Atomicity)** 입니다.

#### DQ(Data Quality) 감사 체크리스트

프로덕션 마트에 쓰기 전 최소한 다음 항목을 검증합니다:

| 검증 항목 | SQL 예시 |
|-----------|----------|
| 행 수 존재 여부 | `SELECT COUNT(*) > 0 FROM staging` |
| NULL 필수 컬럼 검증 | `SELECT COUNT(*) FROM staging WHERE key_col IS NULL` |
| 비정상 값 검증 | `SELECT COUNT(*) FROM staging WHERE amount <= 0` |
| 중복 PK 검증 | `SELECT pk, COUNT(*) FROM staging GROUP BY pk HAVING COUNT(*) > 1` |

---

## 🗄️ 실습 데이터베이스 스키마 (`00_seed_dummy_data.sql`)

| 테이블 | 역할 | 주요 컬럼 |
|--------|------|-----------|
| `dim_customers` | UPSERT 타겟 차원 | `customer_id` (PK), `customer_name`, `email`, `city`, `updated_at` |
| `staging_customers` | UPSERT 인입 스테이징 | `customer_id`, `customer_name`, `email`, `city` |
| `dim_user_scd2` | SCD Type 2 차원 | `scd_id`, `user_id`, `user_name`, `tier`, `address`, `start_date`, `end_date`, `is_current` |
| `staging_user_updates` | SCD 변경분 스테이징 | `user_id`, `user_name`, `tier`, `address` |
| `mart_daily_sales` | 프로덕션 매출 마트 | `batch_date`, `store_id`, `total_orders`, `total_amount` |
| `staging_daily_sales` | 파티션 스왑용 스테이징 | `batch_date`, `store_id`, `order_amount` |

---

## 📋 문제 (Problem Statements)

---

### 📄 문제 01 — 멱등적 데이터 적재 (UPSERT / ON CONFLICT)

> **파일:** [`01_merge_upsert_logic.sql`](./01_merge_upsert_logic.sql)

#### 📌 상황
일별 배치 수집 파이프라인에서 원천 시스템의 고객 정보 변경분을 타겟 데이터 웨어하우스 차원 테이블(`dim_customers`)에 안전하게 동기화해야 합니다. 네트워크 장애나 워크플로우 재시도로 인해 파이프라인이 여러 번 중복 실행되더라도 **PK 충돌 에러나 데이터 중복이 발생하지 않는 멱등성**을 보장해야 합니다.

#### 📝 요구사항
1. `staging_customers`의 데이터를 `dim_customers`에 적재하세요.
2. 이미 존재하는 `customer_id`인 경우 → `customer_name`, `email`, `city`를 갱신하고 `updated_at = CURRENT_TIMESTAMP`로 설정하세요.
3. PostgreSQL `ON CONFLICT (customer_id) DO UPDATE` 문법을 사용하세요.
4. 적재 후 `dim_customers`를 `customer_id ASC`로 조회하여 결과를 검증하세요.

#### 📊 출력 컬럼
`customer_id`, `customer_name`, `email`, `city`, `updated_at`

#### 🔢 정렬
`customer_id ASC`

#### ⚠️ 제약조건
- `EXCLUDED` 키워드를 사용하여 새 인입 데이터를 참조하세요
- 쿼리를 2번 실행해도 결과가 동일해야 합니다 (멱등성 검증)

#### 💡 힌트
- `INSERT INTO dim_customers SELECT … FROM staging_customers ON CONFLICT (customer_id) DO UPDATE SET …`
- `EXCLUDED.customer_name` → 충돌 시 새 값 참조

---

### 📄 문제 02 — SCD Type 2 차원 이력 관리

> **파일:** [`02_scd_type2_dimension.sql`](./02_scd_type2_dimension.sql)

#### 📌 상황
고객의 멤버십 등급(`tier`)이나 거주지 주소(`address`)가 변경될 때 기존 데이터를 덮어쓰지 않고 **과거 이력을 영구 보존**하여, 과거 특정 시점의 데이터 감사가 가능하도록 SCD Type 2 파이프라인을 구축해야 합니다.

#### 📝 요구사항
1. `staging_user_updates`에서 `tier` 또는 `address`가 변경된 유저를 식별하세요.
2. 기존 활성 행(`is_current = 1`)의 `end_date`를 `'2026-08-30 00:00:00'`으로, `is_current = 0`으로 만료 처리하세요.
3. 변경된 유저의 새 버전 + 신규 등록 유저를 `is_current = 1`, `start_date = '2026-08-30'`, `end_date = '9999-12-31 23:59:59'`로 삽입하세요.
4. 전체 감사 이력을 조회하여 이력 추적 상태를 검증하세요.

#### 📊 출력 컬럼
`scd_id`, `user_id`, `user_name`, `tier`, `address`, `start_date`, `end_date`, `is_current`

#### 🔢 정렬
`user_id ASC`, `start_date ASC`

#### 💡 힌트
- **Step 1 (UPDATE):** `WHERE is_current = 1 AND user_id IN (…변경된 유저…)`
- **Step 2 (INSERT):** 변경된 유저 새 버전 + 완전 신규 유저
- 변경 감지: `staging.tier != dim.tier OR staging.address != dim.address`

---

### 📄 문제 03 — DQ 감사 & 원자적 파티션 교체

> **파일:** [`03_staging_atomic_swap.sql`](./03_staging_atomic_swap.sql)

#### 📌 상황
프로덕션 데이터 마트의 신뢰성을 보장하기 위해, 원천 배치 데이터를 마트에 직접 쓰지 않고 **데이터 품질(DQ) 감사**와 **트랜잭션 원자적 파티션 교체**를 수행하는 적재 파이프라인을 구현해야 합니다.

#### 📝 요구사항
1. `staging_daily_sales`에서 `'2026-08-30'` 배치의 총 건수와 매출 총액을 확인하세요.
2. 결측치나 비정상 값(`order_amount IS NULL OR order_amount <= 0`)이 **0건**인지 사전 검증하세요.
3. 검증 통과 시 `mart_daily_sales`에서 해당 일자 기존 데이터를 삭제(`DELETE`)하세요.
4. 스테이징 데이터를 `store_id`별로 집계하여 삽입(`INSERT`)하세요.
5. 최종 마트 데이터를 조회하여 결과를 확인하세요.

#### 📊 출력 컬럼
`batch_date`, `store_id`, `total_orders`, `total_amount`

#### 🔢 정렬
`batch_date ASC`, `store_id ASC`

#### ⚠️ 제약조건
- `DELETE → INSERT`를 하나의 논리적 단위로 실행해야 합니다 (원자성)
- DQ 검증이 실패하면 적재를 중단해야 합니다

#### 💡 힌트
- DQ 감사: `SELECT COUNT(*) FROM staging_daily_sales WHERE order_amount IS NULL OR order_amount <= 0`
- 파티션 삭제: `DELETE FROM mart_daily_sales WHERE batch_date = '2026-08-30'`
- 집계 삽입: `INSERT INTO mart_daily_sales SELECT batch_date, store_id, COUNT(*), SUM(order_amount) FROM staging GROUP BY …`

---

## 🚀 실행 방법 (Execution)

```bash
# Level 3 모든 쿼리 순차 실행 및 결과 출력
python month-01-python-sql/week-01-advanced-sql/level-03-pipeline-idempotency/run.py
```

---

## 📖 더 알아보기 (Further Reading)

- [Kimball Group — Slowly Changing Dimensions](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/type-2/)
- [dbt Documentation — Snapshots (SCD Type 2 구현)](https://docs.getdbt.com/docs/build/snapshots)
- [PostgreSQL 공식 문서 — INSERT ON CONFLICT](https://www.postgresql.org/docs/current/sql-insert.html#SQL-ON-CONFLICT)
- [Airflow Best Practices — Idempotency](https://airflow.apache.org/docs/apache-airflow/stable/best-practices.html)
