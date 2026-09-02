# 🔴 Level 4: 성능 튜닝 & 실행 계획 심화 (Query Tuning & Performance)

> **핵심 주제:** `EXPLAIN (ANALYZE, BUFFERS)` 실행 계획 분석, B-Tree 단일/결합 인덱스 설계, 커버링 인덱스(`INCLUDE`) 기반 `Index Only Scan`, 좌변 가공 및 `EXISTS` 단락 평가(Short-Circuit Evaluation) 안티패턴 리팩토링

---

## 📚 학습 개요 (Introduction)

### 이 레벨에서 배우는 것

"올바른 결과를 내는 쿼리"와 "빠른 쿼리"는 다릅니다. Level 4는 데이터 엔지니어가 반드시 이해해야 할 **쿼리 성능 최적화의 원리**를 다룹니다. PostgreSQL 옵티마이저가 쿼리를 어떻게 실행하는지 읽는 법을 배우고, 인덱스 설계와 안티패턴 리팩토링으로 **수십 배의 성능 차이**를 직접 체감합니다.

| 주제 | 배우는 것 | 왜 중요한가 |
|------|----------|-------------|
| **EXPLAIN ANALYZE** | 옵티마이저의 실행 계획을 읽고 해석하는 법 | 느린 쿼리의 병목 지점을 정확히 진단 |
| **B-Tree 인덱스** | 인덱스가 어떻게 검색 속도를 높이는지 | 50,000행 테이블에서 Seq Scan → Index Scan 전환 체감 |
| **결합/커버링 인덱스** | 다중 조건 쿼리에 최적인 인덱스 구조 | Heap 접근 없이 인덱스만으로 쿼리 완료 (Index Only Scan) |
| **안티패턴 리팩토링** | 흔한 성능 저하 패턴과 해결법 | 프로덕션 장애 예방, 코드 리뷰 역량 |

### 사전 지식 (Prerequisites)

- Level 1~3의 SQL 작성 능력
- `CREATE INDEX`, `WHERE` 절 기본 이해
- 데이터베이스가 디스크에서 데이터를 읽어오는 구조에 대한 기초 개념

---

## 🧠 핵심 개념 해설 (Concept Guide)

### 1. EXPLAIN — 쿼리 실행 계획 분석

#### 실행 계획이란?

SQL 쿼리를 실행하면 PostgreSQL 옵티마이저가 "어떤 순서로, 어떤 방법으로 데이터를 가져올지" 계획을 세웁니다. `EXPLAIN`은 이 계획을 사람이 읽을 수 있는 형태로 보여줍니다.

#### EXPLAIN 옵션 비교

| 명령어 | 동작 | 실제 실행? | 정보 |
|--------|------|-----------|------|
| `EXPLAIN` | 예상 계획만 표시 | ❌ | 예상 비용, 예상 행 수 |
| `EXPLAIN ANALYZE` | 실제 실행 후 계획 표시 | ✅ | 실제 시간, 실제 행 수 |
| `EXPLAIN (ANALYZE, BUFFERS)` | 실행 + I/O 버퍼 통계 | ✅ | 실제 시간 + 디스크/캐시 블록 I/O |

#### 실행 계획 읽는 법

```
Seq Scan on big_orders  (cost=0.00..1234.00 rows=50000 width=48)
                               ↑         ↑      ↑        ↑
                          시작 비용   총 비용  예상 행   행 폭(바이트)
  Filter: ((user_id)::text = 'user_999'::text)
  Rows Removed by Filter: 49950
  Buffers: shared hit=271
  Planning Time: 0.08 ms
  Execution Time: 12.34 ms    ← 실제 소요 시간
```

#### 주요 스캔 방식

| 스캔 방식 | 설명 | 성능 | 발생 조건 |
|-----------|------|------|-----------|
| **Seq Scan** | 테이블 전체를 처음부터 끝까지 순차 탐색 | 🐢 느림 (대용량 시) | 인덱스 없음, 또는 대부분의 행 반환 |
| **Index Scan** | B-Tree 인덱스를 타고 해당 행으로 직접 이동 | 🚀 빠름 | 인덱스 존재 + 소수 행 조회 |
| **Bitmap Index Scan** | 인덱스로 매칭 행 위치 수집 → 한 번에 Heap 접근 | ⚡ 빠름 | 인덱스 존재 + 중간 규모 행 조회 |
| **Index Only Scan** | 인덱스만 읽고 Heap(테이블 본문) 접근 안 함 | 🏆 최고 | 커버링 인덱스 존재 |

---

### 2. B-Tree 인덱스 — 데이터베이스 검색의 핵심 자료구조

#### B-Tree가 빠른 이유

인덱스 없이 50,000행에서 1건을 찾으려면 최악의 경우 **50,000번** 비교해야 합니다. B-Tree 인덱스를 사용하면 **약 16번**(log₂(50,000) ≈ 15.6)의 비교만으로 찾을 수 있습니다.

```
                     ┌─────────────────┐
                     │    Root Node    │
                     │  [M]  [S]  [Z] │
                     └──┬───┬───┬───┬─┘
             ┌─────────┘   │   │   └──────────┐
             ▼             ▼   ▼               ▼
        ┌────────┐    ┌────────┐         ┌────────┐
        │ A ~ L  │    │ M ~ R  │   ...   │ S ~ Z  │
        └────────┘    └────────┘         └────────┘
             │             │                  │
             ▼             ▼                  ▼
        ┌────────┐    ┌────────┐         ┌────────┐
        │ Leaf   │    │ Leaf   │         │ Leaf   │
        │ → Heap │    │ → Heap │         │ → Heap │ ← 실제 테이블 행 위치 포인터
        └────────┘    └────────┘         └────────┘
```

#### 인덱스 생성 문법

```sql
-- 단일 컬럼 인덱스
CREATE INDEX idx_big_orders_user_id ON big_orders (user_id);

-- 결합 인덱스 (복합 인덱스)
CREATE INDEX idx_orders_status_date ON big_orders (status, ordered_at);

-- 커버링 인덱스 (INCLUDE)
CREATE INDEX idx_orders_covering ON big_orders (status, ordered_at) INCLUDE (amount);
```

---

### 3. 결합 인덱스 — 컬럼 순서가 성능을 결정한다

#### 선두 컬럼 규칙 (Leftmost Prefix Rule)

결합 인덱스 `(A, B, C)`는 다음 쿼리에만 효과적입니다:

| WHERE 조건 | 인덱스 사용? | 이유 |
|------------|-------------|------|
| `WHERE A = ?` | ✅ | 선두 컬럼 일치 |
| `WHERE A = ? AND B = ?` | ✅ | 선두 2컬럼 일치 |
| `WHERE A = ? AND B = ? AND C = ?` | ✅ | 전체 컬럼 일치 |
| `WHERE B = ?` | ❌ | 선두 컬럼 A 없음 |
| `WHERE B = ? AND C = ?` | ❌ | 선두 컬럼 A 없음 |

#### 등치(=) 우선 배치 원칙

```sql
-- 쿼리: WHERE status = 'COMPLETED' AND ordered_at >= '2026-08-15'
--                 ↑ 등치(=)                    ↑ 범위(>=)

-- ✅ 올바른 순서: 등치 컬럼 → 범위 컬럼
CREATE INDEX idx ON big_orders (status, ordered_at);

-- ❌ 비효율적 순서: 범위 컬럼 → 등치 컬럼
CREATE INDEX idx ON big_orders (ordered_at, status);
```

> **왜?** B-Tree는 정렬된 구조입니다. 등치 조건으로 먼저 범위를 좁힌 후, 그 안에서 범위 검색하는 것이 훨씬 효율적입니다.

---

### 4. 커버링 인덱스 & Index Only Scan

#### 일반 Index Scan의 한계

```
1. B-Tree 인덱스에서 조건에 맞는 행 위치(TID) 탐색
2. TID를 이용해 Heap Page(테이블 본문)에 접근 → 실제 데이터 읽기
   ↑ 이 단계에서 랜덤 I/O 발생 (느림)
```

#### Index Only Scan으로 개선

`SELECT`하는 컬럼까지 인덱스에 포함(`INCLUDE`)하면, Heap 접근 자체가 불필요해집니다:

```sql
-- SELECT status, ordered_at, amount 쿼리에 대해:
CREATE INDEX idx_covering ON big_orders (status, ordered_at) INCLUDE (amount);
--                                      └─── 검색 키 ───┘           └ 추가 데이터 ┘

-- 실행 계획 결과:
-- Index Only Scan using idx_covering  ← Heap 접근 없음!
--   Heap Fetches: 0                   ← 완전 제거
```

| 항목 | 일반 Index Scan | Index Only Scan |
|------|----------------|-----------------|
| 인덱스 탐색 | ✅ | ✅ |
| Heap 접근 | 필요 (랜덤 I/O) | **불필요** |
| Heap Fetches | N건 | **0건** |
| 성능 | 빠름 | **가장 빠름** |

---

### 5. SQL 안티패턴 — Sargability & Short-Circuit

#### 안티패턴 1: 좌변 가공 (Non-Sargable Predicate)

**Sargable** (Search ARGument ABLE): WHERE 절의 조건이 인덱스를 활용할 수 있는 형태인지를 나타냅니다.

```sql
-- ❌ Non-Sargable: 좌변을 함수로 감쌈 → 인덱스 무력화, Seq Scan 강제
WHERE TO_CHAR(ordered_at, 'YYYY-MM') = '2026-08'

-- ✅ Sargable: 범위 비교로 변환 → Index Range Scan 가능
WHERE ordered_at >= '2026-08-01' AND ordered_at < '2026-09-01'
```

> **원리:** B-Tree 인덱스는 **원본 컬럼 값**으로 정렬되어 있습니다. 컬럼에 함수를 씌우면 함수 결과 값으로는 정렬되어 있지 않기 때문에 인덱스를 활용할 수 없습니다.

#### 안티패턴 2: COUNT(*) > 0 대신 EXISTS

```sql
-- ❌ 비효율: 조건에 맞는 행을 모두 세고 나서 0보다 큰지 비교
SELECT CASE WHEN COUNT(*) > 0 THEN true ELSE false END
FROM big_orders WHERE user_id = 'user_999';
-- → 50건 모두 카운트 (전체 스캔)

-- ✅ 효율: 첫 번째 매칭 행을 찾는 즉시 중단 (Short-Circuit)
SELECT EXISTS(SELECT 1 FROM big_orders WHERE user_id = 'user_999');
-- → 1건 찾으면 즉시 true 반환
```

> **단락 평가(Short-Circuit Evaluation):** `EXISTS`는 첫 번째 매칭 행을 발견하는 순간 나머지 탐색을 **즉시 중단**합니다. 매칭 행이 많을수록 `COUNT(*)`과의 성능 차이가 극대화됩니다.

---

## 🗄️ 실습 데이터베이스 스키마 (`00_seed_dummy_data.sql`)

| 테이블 | 설명 | 규모 |
|--------|------|------|
| `big_orders` | 대용량 주문 테이블 | **50,000건** (`generate_series` 생성) |

| 컬럼 | 타입 | 설명 |
|------|------|------|
| `order_id` | `SERIAL` (PK) | 주문 ID (자동 증가) |
| `user_id` | `VARCHAR` | 사용자 ID (`'user_1'` ~ `'user_999'`) |
| `amount` | `NUMERIC` | 주문 금액 (1,000 ~ 100,000 랜덤) |
| `status` | `VARCHAR` | 주문 상태 (`'COMPLETED'`, `'PENDING'`, `'CANCELLED'`) |
| `ordered_at` | `TIMESTAMP` | 주문 일시 (`generate_series` 기반 분산) |

> **참고:** Level 4의 `EXPLAIN (ANALYZE, BUFFERS)` 실습은 **반드시 PostgreSQL에서 실행**해야 의미 있는 결과를 얻을 수 있습니다. SQLite 호환 러너에서는 실행 계획 분석이 제한적입니다.

---

## 📋 문제 (Problem Statements)

---

### 📄 문제 01 — EXPLAIN ANALYZE & B-Tree 인덱스 스캔 튜닝

> **파일:** [`01_explain_query_plan.sql`](./01_explain_query_plan.sql)

#### 📌 상황
50,000건의 주문 데이터가 적재된 `big_orders` 테이블에서 특정 사용자(`user_id = 'user_999'`)의 주문 내역을 조회하는 쿼리가 서비스 응답 지연을 유발하고 있습니다.

#### 📝 요구사항
1. **인덱스 없는 상태**에서 `EXPLAIN (ANALYZE, BUFFERS)`로 실행 계획을 분석하세요. `Seq Scan`과 높은 버퍼 I/O를 확인합니다.
2. `user_id` 컬럼에 B-Tree 인덱스 `idx_big_orders_user_id`를 생성하세요.
3. **동일 쿼리**의 실행 계획을 재분석하여 `Index Scan` 전환과 성능 개선을 검증하세요.

#### 📊 관찰 포인트
| Before (인덱스 없음) | After (인덱스 생성 후) |
|---------------------|----------------------|
| `Seq Scan` | `Index Scan` 또는 `Bitmap Index Scan` |
| Buffers: shared hit=271+ | Buffers: shared hit=수십 이하 |
| Execution Time: 수십 ms | Execution Time: 1 ms 미만 |

#### 💡 힌트
- `EXPLAIN (ANALYZE, BUFFERS) SELECT * FROM big_orders WHERE user_id = 'user_999';`
- `CREATE INDEX idx_big_orders_user_id ON big_orders (user_id);`
- 인덱스 생성 후 동일 `EXPLAIN` 재실행

---

### 📄 문제 02 — 결합 인덱스 & 커버링 인덱스 (Index Only Scan)

> **파일:** [`02_composite_index_optimization.sql`](./02_composite_index_optimization.sql)

#### 📌 상황
주문 완료 상태와 특정 일자 이후의 주문을 빈번하게 조회하는 다중 조건 쿼리의 성능을 극대화하기 위한 인덱스 설계 전략을 수립해야 합니다.

#### 📝 요구사항
1. `WHERE status = 'COMPLETED' AND ordered_at >= '2026-08-15'` 쿼리에 대해 **등치 조건 선두 배치** 원칙에 따라 `(status, ordered_at)` 결합 인덱스를 생성하세요.
2. `EXPLAIN (ANALYZE, BUFFERS)`로 인덱스 레인지 스캔 효율을 분석하세요.
3. 조회 대상 컬럼 `amount`를 `INCLUDE`하는 **커버링 인덱스**를 생성하여 `Index Only Scan`을 유도하세요.
4. Heap Fetches가 **완전히 제거(0)**됨을 입증하세요.

#### 📊 관찰 포인트
| 결합 인덱스 | 커버링 인덱스 |
|------------|-------------|
| `Index Scan` | `Index Only Scan` |
| Heap Fetches: N건 | **Heap Fetches: 0** |

#### 💡 힌트
- `CREATE INDEX idx_orders_status_date ON big_orders (status, ordered_at);`
- `CREATE INDEX idx_orders_covering ON big_orders (status, ordered_at) INCLUDE (amount);`
- 커버링 인덱스 효과 확인: `SELECT status, ordered_at, amount FROM big_orders WHERE …`

---

### 📄 문제 03 — SQL 안티패턴 리팩토링

> **파일:** [`03_anti_pattern_refactoring.sql`](./03_anti_pattern_refactoring.sql)

#### 📌 상황
대규모 트래픽이 발생하는 프로덕션 데이터베이스에서 CPU 및 I/O 병목을 유발하는 **대표적인 SQL 안티패턴 2가지**를 발견하여 쿼리 리팩토링을 진행해야 합니다.

#### 📝 요구사항

**[안티패턴 1] 좌변 가공 → Sargable 조건으로 변환**
1. `WHERE TO_CHAR(ordered_at, 'YYYY-MM') = '2026-08'` → 인덱스를 활용할 수 없는 비효율 쿼리
2. `WHERE ordered_at >= '2026-08-01' AND ordered_at < '2026-09-01'` → B-Tree 범위 검색 가능하도록 리팩토링

**[안티패턴 2] COUNT(*) > 0 → EXISTS 단락 평가로 변환**
1. `SELECT COUNT(*) > 0 FROM big_orders WHERE user_id = ?` → 전체 행 카운트 (비효율)
2. `SELECT EXISTS(SELECT 1 FROM big_orders WHERE user_id = ?)` → 첫 매칭 시 즉시 반환

#### 📊 관찰 포인트
| 안티패턴 | 리팩토링 후 |
|---------|------------|
| `Seq Scan` (좌변 함수) | `Index Scan` (범위 비교) |
| 전체 행 카운트 | 첫 매칭 즉시 중단 |

#### 💡 힌트
- Sargable 변환: 함수를 우변으로 이동하여 원본 컬럼 직접 비교
- EXISTS: `SELECT EXISTS(SELECT 1 FROM … WHERE … LIMIT 1)` — PostgreSQL은 `EXISTS` 내부에서 자동으로 LIMIT 1과 유사하게 동작합니다

---

## 🚀 실행 방법 (Execution)

```bash
# Level 4 모든 쿼리 순차 실행 및 결과 출력 (PostgreSQL 권장)
python month-01-python-sql/week-01-advanced-sql/level-04-tuning-explain/run.py
```

> ⚠️ Level 4의 실행 계획 분석은 **PostgreSQL 12+** 환경에서 직접 실행할 때 가장 의미 있는 결과를 얻을 수 있습니다.

---

## 📖 더 알아보기 (Further Reading)

- [PostgreSQL 공식 문서 — Using EXPLAIN](https://www.postgresql.org/docs/current/using-explain.html)
- [PostgreSQL 공식 문서 — Index Types](https://www.postgresql.org/docs/current/indexes-types.html)
- [Use The Index, Luke! (인덱스 설계 바이블)](https://use-the-index-luke.com/)
- [pgMustard — EXPLAIN 시각화 도구](https://www.pgmustard.com/)
- [Markus Winand — SQL Performance Explained](https://sql-performance-explained.com/)
