# Week 05 실습 과제 해설

정답 SQL 파일은 레슨 파일 전체 복사본 끝에 과제 쿼리를 더한 것입니다. `diff`로 원본과 비교해 보세요.

## Level 1 ([정답](./ex1_weekend_category_sales.sql))
- 결과: Electronics 270,000 / Furniture 300,000 (2026-08-30 일요일 주문 3건, 08-31 월요일 주문은 제외).
- 날짜 조건을 `date_id BETWEEN 20260801 AND 20260831` 같은 숫자 범위 대신 `dim_date` 속성으로 거는 것이 스타 스키마의 장점입니다. "주말", "공휴일", "회계 분기" 같은 비즈니스 달력 로직을 차원 하나에 모아 둘 수 있습니다.

## Level 2 ([정답](./ex2_scd_type2_cust_102.sql))
- 새 버전을 넣기 전에 기존 활성 버전을 먼저 만료(`effective_to = 변경 전날`, `is_current = 0`)해야 "현재 버전이 2개"인 순간이 생기지 않습니다. 실무에서는 두 문장을 하나의 트랜잭션으로 묶습니다.
- 현재 상태 조회는 `WHERE is_current = 1`, 과거 시점 조회는 `WHERE '날짜' BETWEEN effective_from AND effective_to`를 씁니다.

## Level 3 ([정답](./ex3_avg_fulfillment_lag.sql))
- 원본 데이터(주문 1건)로는 평균이 2.00일입니다. 정답은 출고 진행 단계가 다른 주문을 추가해 평균 2.67일(출고 완료 3건 기준)을 계산합니다.
- `AVG`는 NULL을 무시하므로 아직 출고되지 않은 주문은 자동으로 빠집니다. "미출고 주문을 0일로 볼지"는 지표 정의 문제이므로 `COUNT(fulfillment_lag_days)`를 함께 보여 분모를 명확히 합니다.

## Level 4 ([모범 답안](./ex4_explain_plan_answer.md))
- 스노우플레이크: `SCAN p` + 행마다 `SEARCH` 2회(조인), OBT: `SCAN` 1회(조인 없음). 인덱스가 없으면 조인 비용이 랜덤 I/O로 커지고, OBT는 넓은 행을 순차로 읽는 비용이 커집니다.
