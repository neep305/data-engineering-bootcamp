# Week 05 Level 4 과제 모범 답안: 스노우플레이크 vs OBT 실행 계획

`python3 level-04-schema-optimization/run.py` 의 실습 03 결과(SQLite `EXPLAIN QUERY PLAN`):

| 모델 | 실행 계획 | 의미 |
| --- | --- | --- |
| 스노우플레이크(정규화) | `SCAN p` → `SEARCH s USING INDEX (subcategory_id=?)` → `SEARCH c USING INDEX (category_id=?)` | 상품 테이블을 전체 스캔하면서 **행마다** 서브카테고리·카테고리를 PK 인덱스로 조회(Nested Loop Join) |
| OBT(와이드 비정규화) | `SCAN obt_sales_flat_mart` | 조인 없이 테이블 하나만 전체 스캔 |

## 인덱스가 없을 때 I/O의 구조적 차이

1. **조인 횟수**: 스노우플레이크는 `category_name = 'Electronics'` 필터가 가장 바깥 차원(`category_dim`)에 있어서, 필터를 적용하려면 상품 → 서브카테고리 → 카테고리 순으로 **2번 조인**해야 합니다. 상품 행 N개마다 인덱스 탐색 2회(랜덤 I/O)가 발생합니다. 조인 키에 PK 인덱스조차 없다면 Nested Loop가 `N × M × K` 행을 읽는 최악의 경우가 됩니다.
2. **필터 위치**: OBT는 `category_name`이 같은 행에 있으므로 한 번의 순차 스캔(sequential I/O)으로 필터링이 끝납니다. 읽는 페이지 수 = OBT 테이블의 페이지 수입니다.
3. **행 폭(width) 트레이드오프**: OBT는 차원 속성을 반복 저장하므로 행이 넓고 테이블 페이지 수가 많습니다. 필요한 컬럼이 적어도 행 전체를 읽는 행 기반 스토리지에서는 스캔 I/O가 커집니다. 반대로 컬럼 기반 DW(BigQuery, Snowflake, Redshift)는 필요한 컬럼만 읽으므로 OBT의 단점이 줄어듭니다.
4. **결론**: 인덱스가 없을 때 스노우플레이크는 "작은 테이블 여러 개 + 조인 비용(랜덤 I/O, 해시/중첩 루프)", OBT는 "큰 테이블 하나 + 조인 없는 순차 I/O"입니다. 분석 쿼리가 많은 마트 계층은 OBT/스타 스키마로, 갱신이 잦은 원천 정합성 계층은 정규화 모델로 두는 것이 일반적입니다. 필터 컬럼(`category_name`)에 인덱스를 만들면 OBT는 `SEARCH ... USING INDEX`로 바뀌어 스캔 범위가 줄어듭니다.
