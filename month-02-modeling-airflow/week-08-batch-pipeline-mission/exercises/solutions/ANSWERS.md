# Week 08 실습 과제 해설

## Level 1 ([정답](./ex1_schema_validator.py))
- `re.match`는 앞부분만 맞아도 통과하므로(`...10:15:00Z`가 통과) 반드시 `re.fullmatch`를 씁니다.
- 정규식은 형태만 봅니다. `2026-02-30T10:00:00`처럼 달력에 없는 날짜는 `datetime.strptime`으로 한 번 더 걸러야 합니다.

## Level 2 ([정답](./ex2_dim_customer_scd2_loader.py))
- 추적 속성을 튜플로 묶어 `(old_tier, old_city, old_phone) != (tier, city, phone)`처럼 비교하면 속성이 늘어나도 조건문이 길어지지 않습니다.
- `cust.get("phone_number")`로 키가 없는 기존 입력과 호환합니다. 실무에서는 스키마 변경(컬럼 추가) 시 기존 행의 값이 NULL이므로, 첫 적재 때 NULL → 실제 번호 변경이 "변경"으로 잡혀 버전이 대량 발급되지 않도록 백필 정책을 정해야 합니다.

## Level 3 ([정답](./ex3_null_and_range_checker.py))
```sql
SELECT COUNT(*) FROM fact_daily_sales f
LEFT JOIN dim_user_scd2 d ON f.user_sk = d.user_sk
WHERE d.user_sk IS NULL;
```
- `LEFT JOIN ... IS NULL`(anti-join)은 NULL 키까지 고아로 잡습니다. `WHERE user_sk NOT IN (SELECT user_sk FROM dim)`은 서브쿼리에 NULL이 섞이면 결과가 비어 버리는 함정이 있습니다.
- DW에서는 고아 팩트를 버리는 대신 "Unknown(-1)" 멤버 행에 연결하는 방식도 많이 씁니다.

## Level 4
- 종합 미션은 별도 정답 코드가 없습니다. 레슨 DAG를 실행해 감사 로그를 확인하는 과제이며, 채점기가 SQLite DW(기본) 또는 PostgreSQL(`--postgres`)로 실행 결과를 검증합니다.
- 예시 출력(SQLite 대체 실행): `태스크 8개 모두 success, fact 2건 적재, 감사 로그 RUN-20260830-... SUCCESS`.
