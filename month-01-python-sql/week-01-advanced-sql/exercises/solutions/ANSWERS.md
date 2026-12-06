# Week 01 실습 과제 해설

## Exercise 1 - Category Top-N Filter
정답: [ex1_top2_per_category.sql](./ex1_top2_per_category.sql)

윈도우 함수는 `WHERE`보다 늦게 계산되므로 같은 `SELECT`의 `WHERE`에서 `ranking`을 쓸 수 없습니다.
CTE(또는 서브쿼리)로 순위를 먼저 계산한 뒤 바깥에서 `WHERE ranking <= 2`로 거릅니다.
Furniture의 `Ergonomic Chair`와 `Standing Desk`는 매출이 같으므로, 결과를 항상 같게 하려면 `ORDER BY sales_amount DESC, product_name`처럼 tie-breaker를 추가합니다.
"동점자를 모두 포함"이 요구사항이라면 `ROW_NUMBER()` 대신 `RANK()`/`DENSE_RANK()`를 씁니다.

## Exercise 2 - Inactivity Threshold Experiment
정답: [ex2_sessionization_10min.sql](./ex2_sessionization_10min.sql)

| 기준 | 세션 수 | 근거 |
| --- | --- | --- |
| 30분 (1800초) | 3 | user_A의 09:12 → 09:47 (35분) 공백에서만 분할 |
| 10분 (600초) | 4 | 추가로 user_B의 10:00 → 10:10 간격이 정확히 600초라 `>=` 조건에 걸려 분할 |

임계값이 짧아질수록 세션 수는 늘고 세션당 이벤트 수·체류 시간은 줄어듭니다. 경계값을 `>=`로 둘지 `>`로 둘지도 지표에 영향을 주므로 팀 정의서에 명시해야 합니다.

## Exercise 3 - Point-in-Time Snapshot Query
정답: [ex3_point_in_time_snapshot.sql](./ex3_point_in_time_snapshot.sql)

`02_scd_type2_dimension.sql` 실행 후 2026-06-01에 유효했던 버전은 `USR_1 SILVER / Gangnam-gu, Seoul`, `USR_2 GOLD / Haeundae-gu, Busan` 두 건입니다.
`USR_1`의 VIP 버전과 신규 고객 `USR_3`는 2026-08-30부터 유효하므로 제외됩니다. `is_current = 1`은 "지금" 기준이므로 과거 시점 조회에 쓰면 안 됩니다.

## Exercise 4 - Execution Plan Benchmark
정답: [ex4_sargable_refactor.sql](./ex4_sargable_refactor.sql)

PostgreSQL에서 `ordered_at` 인덱스를 만든 뒤 `EXPLAIN (ANALYZE, BUFFERS)`로 비교하면 다음과 같은 경향이 나와야 합니다(절대값은 환경마다 다름).

| 쿼리 | 예상 실행 계획 | 관찰 포인트 |
| --- | --- | --- |
| `TO_CHAR(ordered_at,'YYYY-MM') = '2026-08'` | `Seq Scan` (+ Filter) | 모든 행에 함수 적용, `shared hit/read`가 테이블 전체 페이지 수에 비례 |
| `ordered_at >= '2026-08-01' AND ordered_at < '2026-09-01'` | `Index (Only) Scan` / `Bitmap Index Scan` | 범위 내 페이지만 읽음, buffer 수·실행 시간 감소 |
| `COUNT(*) > 0` vs `EXISTS(SELECT 1 ...)` | 둘 다 인덱스를 쓰더라도 `EXISTS`는 첫 행에서 중단 | `rows`와 실행 시간 차이 |

데이터 대부분이 2026-08이면 옵티마이저가 범위 조건에도 Seq Scan을 고를 수 있습니다. 선택도(selectivity)가 실행 계획을 결정한다는 점까지 설명하면 만점입니다.
