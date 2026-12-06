# ⚪ Level 0: SQL 기초 선수 과정 (SQL Basics)

> **핵심 주제:** `SELECT`, `WHERE`, `ORDER BY`, `LIMIT`, 집계 함수, `GROUP BY`, `HAVING`, `INNER JOIN`, `LEFT JOIN`
>
> SQL을 처음 배우거나 오랜만에 다시 본다면 Level 1(CTE & 윈도우 함수)을 시작하기 전에 이 과정을 먼저 끝내세요. 이미 아래 학습 목표의 쿼리를 막힘없이 작성할 수 있다면 [Level 1](../level-01-basic-analysis/README.md)부터 시작해도 됩니다.

---

## 📚 학습 개요 (Introduction)

### 학습 목표

이 과정을 끝내면 다음을 직접 작성하고 설명할 수 있어야 합니다.

- 필요한 컬럼과 행만 골라 정렬된 결과를 조회한다. (`SELECT`, `WHERE`, `ORDER BY`, `LIMIT`)
- `AND`, `BETWEEN`, `IN`, `LIKE`, `IS NULL`로 조건을 표현하고, `= NULL`이 왜 동작하지 않는지 설명한다.
- `COUNT`, `SUM`, `AVG`, `MIN`, `MAX`로 데이터를 요약하고 `GROUP BY`로 그룹별 집계를 만든다.
- `WHERE`와 `HAVING`의 차이를 SQL 실행 순서로 설명한다.
- `INNER JOIN`과 `LEFT JOIN`의 결과 차이를 알고, `LEFT JOIN ... IS NULL`로 "짝이 없는 행"을 찾는다.
- JOIN과 GROUP BY를 결합하여 간단한 매출 리포트를 만든다.

### 준비물

- Python 3.11+ (표준 라이브러리 `sqlite3`만 사용, 별도 설치 없음)
- 선택: PostgreSQL 12+ 와 DBeaver/DataGrip/`psql` 같은 SQL 클라이언트

---

## 🧠 핵심 개념 해설 (Concept Guide)

### 1. SQL은 작성 순서와 실행 순서가 다르다

```sql
SELECT   category, COUNT(*) AS product_count   -- 5. 보여 줄 컬럼 결정
FROM     shop_products                          -- 1. 어떤 테이블에서
WHERE    price >= 5000                          -- 2. 개별 행 거르기
GROUP BY category                               -- 3. 그룹으로 묶기
HAVING   COUNT(*) >= 2                          -- 4. 그룹 거르기
ORDER BY product_count DESC                     -- 6. 정렬
LIMIT    3;                                     -- 7. 개수 제한
```

이 순서를 기억하면 "왜 `WHERE`에서 `COUNT(*)`를 쓸 수 없는지", "왜 `ORDER BY`에서는 `SELECT`의 별칭을 쓸 수 있는지"가 자연스럽게 이해됩니다.

### 2. NULL은 "값이 없음"이다

`NULL`은 0이나 빈 문자열이 아니라 "알 수 없음"입니다. `city = NULL`은 참도 거짓도 아니므로 어떤 행도 반환하지 않습니다. 반드시 `IS NULL` / `IS NOT NULL`을 사용하세요. 집계 함수(`SUM`, `COUNT(col)`)는 NULL을 무시하고, `COUNT(*)`는 행 자체를 셉니다.

### 3. WHERE vs HAVING

| 구분 | 대상 | 집계 함수 사용 | 예시 |
|------|------|----------------|------|
| `WHERE` | 그룹을 만들기 전 개별 행 | ❌ | `WHERE status = 'COMPLETED'` |
| `HAVING` | 그룹을 만든 후 집계 결과 | ✅ | `HAVING COUNT(*) >= 2` |

### 4. INNER JOIN vs LEFT JOIN

```
shop_customers (5명)            shop_orders (9건)
 1 Minjun   ─────────────────── 1001, 1002, 1007
 2 Seoyeon  ─────────────────── 1003, 1005
 3 Jiho     ─────────────────── 1004, 1008
 4 Sua      ─────────────────── 1006, 1009
 5 Woojin   (주문 없음)
```

| JOIN | 결과 | Woojin |
|------|------|--------|
| `INNER JOIN` | 양쪽에 짝이 있는 행만 (9행) | 사라짐 |
| `LEFT JOIN` | 왼쪽 테이블의 모든 행 유지 (10행) | 주문 컬럼이 NULL로 남음 |

`LEFT JOIN` 후 `WHERE o.order_id IS NULL`을 걸면 "주문이 없는 고객"만 남습니다. 이탈 고객, 판매 부진 상품, 누락 데이터 검증에 자주 쓰는 패턴입니다.

> ⚠️ **LEFT JOIN의 함정:** 오른쪽 테이블 조건(`o.status = 'COMPLETED'`)을 `WHERE`에 두면 NULL 행이 걸러져 결과가 `INNER JOIN`과 같아집니다. 왼쪽 행을 모두 유지하려면 그 조건을 `ON` 절에 두세요. ([04_join_group_by_report.sql](./04_join_group_by_report.sql) Query #1 참고)

---

## 🗄️ 실습 데이터베이스 스키마 ([00_seed_dummy_data.sql](./00_seed_dummy_data.sql))

Level 1의 `users`/`orders`/`products`와 같은 데이터베이스에서 실습해도 충돌하지 않도록 `shop_` 접두사를 사용합니다.

| 테이블 | 한 행의 의미 | 주요 컬럼 | 실습 포인트 |
|--------|--------------|-----------|-------------|
| `shop_customers` | 고객 한 명 (5행) | `customer_id`, `customer_name`, `city`, `membership_tier`, `signup_date` | `city`가 NULL이고 주문이 없는 고객(Woojin) |
| `shop_products` | 판매 상품 하나 (6행) | `product_id`, `product_name`, `category`, `price` | 한 번도 주문되지 않은 상품(Notebook) |
| `shop_orders` | 주문 한 건 (9행) | `order_id`, `customer_id`, `product_id`, `quantity`, `order_date`, `status` | `COMPLETED` / `CANCELLED` / `PENDING` 상태 혼재 |

---

## 📋 문제 (Problem Statements)

각 SQL 파일 상단에 문제 지문이 있고, 아래에 모범 답안 쿼리가 있습니다. 먼저 답안을 가리고 직접 작성해 본 뒤 비교하세요.

### 📄 [01_select_where.sql](./01_select_where.sql) — 행과 컬럼 고르기

* **🎯 목표:** `SELECT`, `WHERE`(`=`, `AND`, `BETWEEN`, `IS NULL`, `LIKE`), `ORDER BY`, `LIMIT`, 별칭(`AS`)
* **📋 문제:** 전체 고객 목록, 서울 거주 고객, 10,000~100,000원 상품, 3월 10일 이후 완료 주문, 도시 정보가 없는 고객, 이름이 'S'로 시작하는 고객, 가장 비싼 상품 Top 3를 각각 조회하세요. (7개 쿼리)

### 📄 [02_aggregate_group_by.sql](./02_aggregate_group_by.sql) — 요약하기

* **🎯 목표:** `COUNT`, `COUNT(DISTINCT)`, `SUM`, `MIN`, `MAX`, `AVG`, `GROUP BY`, `HAVING`
* **📋 문제:** 전체 주문 수와 주문 고객 수, 상태별 주문 수, 완료 주문 기준 고객별 주문 수·수량, 상품이 2개 이상인 카테고리의 가격 통계를 구하세요. (4개 쿼리)

### 📄 [03_join_basics.sql](./03_join_basics.sql) — 테이블 연결하기

* **🎯 목표:** `INNER JOIN`, `LEFT JOIN`, 테이블 별칭, `LEFT JOIN ... IS NULL` 안티 조인
* **📋 문제:** 모든 주문에 고객 이름·상품 이름·주문 금액을 붙이고, 주문이 없는 고객과 주문되지 않은 상품을 찾으세요. (3개 쿼리)

### 📄 [04_join_group_by_report.sql](./04_join_group_by_report.sql) — 종합 미션: 3월 매출 리포트

* **🎯 목표:** JOIN + GROUP BY + HAVING 결합, `COALESCE`, `ON` 절 조건 vs `WHERE` 절 조건
* **📋 문제:** `COMPLETED` 주문만 매출로 인정하여 고객별(주문 없는 고객은 0원 포함), 카테고리별, 도시별(매출 50,000원 이상만) 매출 리포트를 만드세요. (3개 쿼리)

---

## 🚀 실행 방법 (Execution)

```bash
# 저장소 루트에서 실행: 메모리 SQLite에 시드 데이터를 적재하고 01~04 쿼리를 실행한 뒤
# 각 결과가 기대값과 같은지 검증합니다. 하나라도 다르면 ❌ 표시와 함께 종료 코드 1을 반환합니다.
python month-01-python-sql/week-01-advanced-sql/level-00-sql-basics/run.py
```

쿼리를 직접 수정해 보고 다시 실행하세요. 예를 들어 `04_join_group_by_report.sql` Query #1의 `AND o.status = 'COMPLETED'`를 `WHERE` 절로 옮기면 Woojin 행이 사라지면서 ❌가 표시됩니다. 왜 그런지 설명할 수 있다면 Level 0을 마친 것입니다.

PostgreSQL에서 직접 실습하려면 SQL 클라이언트에서 `00_seed_dummy_data.sql`을 먼저 실행한 뒤 01~04 파일을 순서대로 실행하세요. 모든 쿼리는 PostgreSQL과 SQLite에서 같은 결과를 내는 표준 문법만 사용합니다.

> ℹ️ `run.py`는 SQLite 로컬 검증입니다. 러너 통과만으로 PostgreSQL 호환성이 보장되지는 않습니다.

---

## ✍️ 추가 연습 문제 (Try It Yourself)

정답 파일은 제공하지 않습니다. 결과를 손으로 계산한 값과 비교해 보세요.

1. `PENDING` 또는 `CANCELLED` 상태의 주문을 `IN`을 사용해 조회하세요. (2행)
2. 멤버십 등급(`membership_tier`)별 고객 수를 구하세요. (VIP 1, Gold 2, Silver 2)
3. 상품별 완료 주문 수량 합계를 구하되, 한 번도 팔리지 않은 상품도 0으로 포함하세요. (힌트: `LEFT JOIN` + `ON` 절 조건 + `COALESCE`)
4. 완료 주문 매출이 가장 큰 날짜(`order_date`) 하나를 구하세요. (힌트: `GROUP BY` + `ORDER BY ... DESC` + `LIMIT 1`)

---

## 📖 더 알아보기 (Further Reading)

- [PostgreSQL 공식 튜토리얼 — The SQL Language](https://www.postgresql.org/docs/current/tutorial-sql.html)
- [PostgreSQL 공식 문서 — Joined Tables](https://www.postgresql.org/docs/current/queries-table-expressions.html#QUERIES-JOIN)
- [SQLite 공식 문서 — SELECT](https://www.sqlite.org/lang_select.html)
