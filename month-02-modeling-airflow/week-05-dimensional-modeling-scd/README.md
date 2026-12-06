# 📂 Week 05: 차원 모델링 & 데이터 변경 이력 관리 (Dimensional Modeling & SCD)

> **💡 학습 가이드**  
> 데이터 웨어하우스(DW)와 비즈니스 인텔리전스(BI)의 근간은 **스타 스키마(Star Schema)**와 **느리게 변화하는 차원(SCD)**의 정합성 유지에 있습니다.  
> 본 가이드는 **기본 스타 스키마 및 Fact/Dimension 모델링(Level 1)**부터 **SCD Type 1 & Type 2 변경 이력 관리(Level 2)**, **일치 차원(Conformed Dim) 및 무측도 팩트(Level 3)**, **정규화 vs 비정규화(OBT) 성능 튜닝(Level 4)**까지 단계별로 체계화되어 있습니다.  
> **모든 레벨에는 각각 3개씩, 총 12개의 실제 독립 실행 가능한 SQL 스크립트 및 Python 검증 러너(`run.py`)가 제공됩니다.**

관계형 DB 설계와 ERD가 처음이라면 [Level 0: 관계형 스키마 설계와 ERD](./level-00-relational-schema-erd/README.md)를 먼저 진행하세요.
요구사항에서 테이블을 나누고 PK/FK, 1:1·1:N·N:M 관계, 제약조건과 JOIN을 설계한 뒤 기존 Level 1~4로 이어집니다.
위의 12개 SQL 구성은 Level 1~4 기준이며, Level 0에는 별도의 DDL과 메모리 SQLite 검증 러너가 있습니다.

저장소 루트에서 실행합니다. Python 3 표준 라이브러리만 사용하며 외부 DB 연결이나 파일 삭제는 없습니다.

```bash
python3 month-02-modeling-airflow/week-05-dimensional-modeling-scd/level-00-relational-schema-erd/run.py
```

이 명령은 SQLite의 관계 제약과 주문 합계를 검증합니다. PostgreSQL 호환성 검증은 아닙니다.

---

## 🗺️ 학습 로드맵 & 실습 쿼리 구성

```
[Level 1: 스타 스키마 & 차원 모델링 기초 (Star Schema)]
  ├─ 01_dim_date.sql                 👉 날짜 차원 테이블(Dim Date) 생성 및 다차원 속성 정의
  ├─ 02_dim_user_product.sql         👉 사용자 & 상품 차원 테이블 대리키(Surrogate Key) 모델링
  └─ 03_fact_sales_transaction.sql   👉 트랜잭션 팩트(Fact Sales) 생성 및 다차원 스타 스키마 조인 집계

[Level 2: 데이터 변경 이력 관리 (SCD Type 1 & 2)]
  ├─ 01_scd_type1_overwrite.sql      👉 SCD Type 1: 최신값 단순 덮어쓰기 (이력 미보존)
  ├─ 02_scd_type2_versioning.sql     👉 SCD Type 2: 유효기간(effective_from/to) 기반 버전 이력 보존
  └─ 03_point_in_time_analytics.sql  👉 과거 시점 스냅샷(Point-in-Time) 정확한 주문 조인 분석

[Level 3: 고급 팩트 & 전사 일치 차원 (Conformed & Factless)]
  ├─ 01_conformed_dimension_bus.sql  👉 전사 버스 매트릭스(Bus Matrix) & 일치 차원(Conformed Dim) 공유
  ├─ 02_factless_fact_coverage.sql   👉 무측도 팩트 테이블(Factless Fact): 프로모션 미판매 상품 분석
  └─ 03_accumulating_snapshot.sql    👉 누적 스냅샷 팩트(Accumulating Snapshot): 단계별 리드타임 측정

[Level 4: 스키마 성능 최적화 & 튜닝 (Optimization & OBT)]
  ├─ 01_snowflake_normalization.sql  👉 스노우플레이크 스키마(Snowflake Schema) 다계층 3NF 정규화
  ├─ 02_wide_denormalized_mart.sql   👉 클라우드 DW용 비정규화 와이드 마트 (One Big Table / OBT)
  └─ 03_benchmarking_queries.sql     👉 다중 조인 vs 단일 OBT 스캔 실행 계획(EXPLAIN) 비교
```

---

## 🟢 Level 1: 스타 스키마 & 차원 모델링 기초

BI 도구에서 손쉽게 슬라이스/다이스(Slice & Dice)할 수 있도록 중심 팩트 테이블과 주변 차원 테이블을 연결합니다.

### 📚 핵심 개념
1. **대리키 (Surrogate Key, SK):** 자연키(Natural Key)의 변경에 영향받지 않도록 DW 내부에서 발급하는 정수형 인조 키.
2. **날짜 차원 (Dim Date):** 요일, 분기, 주말 여부, 공휴일 여부를 사전에 계산해 둔 핵심 차원.
3. **트랜잭션 팩트 (Transaction Fact):** 주문, 결제 등 비즈니스 이벤트 발생 시 행이 추가되는 가장 세밀한 단위(Grain)의 팩트 테이블.

* 📄 [01_dim_date.sql](./level-01-star-schema/01_dim_date.sql)
* 📄 [02_dim_user_product.sql](./level-01-star-schema/02_dim_user_product.sql)
* 📄 [03_fact_sales_transaction.sql](./level-01-star-schema/03_fact_sales_transaction.sql)
* 🚀 **실행 러너:** `python level-01-star-schema/run.py`

---

## 🟡 Level 2: 데이터 변경 이력 관리 (SCD Type 1 & 2)

고객 등급이나 주소의 변경 이력을 정확히 추적하여 과거 시점 분석(Point-in-time Analysis)을 지원합니다.

### 📚 핵심 개념
1. **SCD Type 1 (Overwrite):** 최신 상태만 필요할 때 기존 값을 덮어씀.
2. **SCD Type 2 (Add New Row):** `effective_from`, `effective_to`, `is_current` 플래그를 두어 변경 이력을 누적.
3. **Point-in-Time Join:** 과거 특정 시점의 주문을 그 당시 유효했던 차원 레코드(`order_date BETWEEN effective_from AND effective_to`)와 정확히 매핑.

* 📄 [01_scd_type1_overwrite.sql](./level-02-scd-management/01_scd_type1_overwrite.sql)
* 📄 [02_scd_type2_versioning.sql](./level-02-scd-management/02_scd_type2_versioning.sql)
* 📄 [03_point_in_time_analytics.sql](./level-02-scd-management/03_point_in_time_analytics.sql)
* 🚀 **실행 러너:** `python level-02-scd-management/run.py`

---

## 🟠 Level 3: 고급 팩트 & 전사 일치 차원 (Conformed & Factless)

다양한 비즈니스 프로세스(영업, 재고, 물류)를 표준화된 아키텍처로 통합합니다.

### 📚 핵심 개념
1. **일치 차원 (Conformed Dimension):** 영업 팩트와 재고 팩트가 동일한 상품/날짜 차원을 참조하여 전사 지표를 통합 산출.
2. **무측도 팩트 (Factless Fact):** 측정값 없이 이벤트의 발생 사실이나 커버리지 관계만 기록.
3. **누적 스냅샷 팩트 (Accumulating Snapshot):** 주문 수명주기의 마일스톤 날짜들을 갱신하며 구간별 리드타임(소요 일수)을 측정.

* 📄 [01_conformed_dimension_bus.sql](./level-03-conformed-factless/01_conformed_dimension_bus.sql)
* 📄 [02_factless_fact_coverage.sql](./level-03-conformed-factless/02_factless_fact_coverage.sql)
* 📄 [03_accumulating_snapshot.sql](./level-03-conformed-factless/03_accumulating_snapshot.sql)
* 🚀 **실행 러너:** `python level-03-conformed-factless/run.py`

---

## 🔴 Level 4: 스키마 성능 최적화 & 튜닝 (Optimization & OBT)

클라우드 DW 환경에 맞추어 조인 오버헤드를 줄이고 쿼리 처리량을 극대화합니다.

### 📚 핵심 개념
1. **스노우플레이크 스키마 (Snowflake Schema):** 차원 테이블을 3정규형으로 분할하여 저장 효율을 높이나 조인 비용 증가.
2. **One Big Table (OBT):** 모든 차원 속성을 팩트에 비정규화하여 조인을 제거하고 초고속 컬럼 스캔 지원.
3. **쿼리 플랜 비교:** 다단계 JOIN 연산과 단일 테이블 Range Scan의 I/O 비용 차이를 정량 분석.

* 📄 [01_snowflake_normalization.sql](./level-04-schema-optimization/01_snowflake_normalization.sql)
* 📄 [02_wide_denormalized_mart.sql](./level-04-schema-optimization/02_wide_denormalized_mart.sql)
* 📄 [03_benchmarking_queries.sql](./level-04-schema-optimization/03_benchmarking_queries.sql)
* 🚀 **실행 러너:** `python level-04-schema-optimization/run.py`

---

## 🛠️ 실습 과제

> ✅ **자동 채점 & 정답:** 과제를 풀고 [`exercises/check.py`](./exercises/README.md)로 채점하세요. 정답과 해설은 [`exercises/solutions/`](./exercises/solutions/ANSWERS.md)에 있습니다.

1. **[Level 1 과제]** [03_fact_sales_transaction.sql](./level-01-star-schema/03_fact_sales_transaction.sql)을 수정하여, 2026년 8월 주말(`is_weekend = 1`)에 발생한 카테고리별 총 매출액을 구하는 집계 쿼리를 작성하세요.
2. **[Level 2 과제]** [02_scd_type2_versioning.sql](./level-02-scd-management/02_scd_type2_versioning.sql)에 새로운 고객 `CUST_102`의 가입 및 주소 변경 이력을 추가하고, 현재 시점의 유효 레코드(`is_current = 1`)만 필터링하세요.
3. **[Level 3 과제]** [03_accumulating_snapshot.sql](./level-03-conformed-factless/03_accumulating_snapshot.sql)에서 전체 주문 중 결제부터 출고까지의 평균 소요 일수(`AVG(fulfillment_lag_days)`)를 구하세요.
4. **[Level 4 과제]** [03_benchmarking_queries.sql](./level-04-schema-optimization/03_benchmarking_queries.sql)의 실행 계획을 확인하고, 스노우플레이크 모델과 OBT 모델에서 인덱스가 없을 때 발생하는 I/O의 구조적 차이를 설명하세요.

---

## 🎯 기술 면접 & 실무 Q&A

* **Q: 스타 스키마에서 대리키(Surrogate Key)를 자연키(Natural Key) 대신 사용하는 이유는 무엇인가요?**
  * **A:** 원천 시스템의 비즈니스 자연키는 정책 변경(예: 유저 아이디 변경, 병합 등)으로 바뀔 수 있으며 문자열 타입인 경우가 많아 JOIN 성능이 떨어집니다. DW 내부에서 단조 증가하는 단순 정수형 대리키를 발급하면 **JOIN 속도가 극대화**되고, **SCD Type 2의 여러 버전 이력을 동일 자연키에 대해 고유하게 식별**할 수 있습니다.
* **Q: 트랜잭션 팩트, 주기적 스냅샷 팩트, 누적 스냅샷 팩트의 차이는 무엇인가요?**
  * **A:** **트랜잭션 팩트**는 주문/결제 등 개별 이벤트 발생 시 1행씩 추가되며 가장 세밀합니다. **주기적 스냅샷 팩트**는 일별/월별 말일 기준의 계좌 잔액, 재고 수량 등 특정 시점의 상태를 정기적으로 캡처합니다. **누적 스냅샷 팩트**는 주문 ➔ 출고 ➔ 배송처럼 수명주기가 정해진 프로세스에서 마일스톤이 진행될 때마다 기존 행의 날짜 컬럼을 갱신하며 리드타임을 측정합니다.
