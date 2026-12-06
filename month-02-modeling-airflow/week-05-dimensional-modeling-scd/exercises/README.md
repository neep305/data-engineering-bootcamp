# Week 05 실습 과제 채점기 & 정답

[Week 05 README](../README.md)의 **🛠️ 실습 과제** 4개를 자동으로 채점합니다.
모든 명령은 `week-05-dimensional-modeling-scd/` 폴더에서 실행합니다. 표준 라이브러리(`sqlite3`)만 사용합니다.

| 과제 | 채점 대상 (기본값) | 채점 명령 |
| --- | --- | --- |
| Level 1 - 8월 주말 카테고리 매출 | `level-01-star-schema/03_fact_sales_transaction.sql` 수정 | `python3 exercises/check.py ex1` |
| Level 2 - CUST_102 SCD2 이력 | `level-02-scd-management/02_scd_type2_versioning.sql` 수정 | `python3 exercises/check.py ex2` |
| Level 3 - 평균 결제→출고 일수 | `level-03-conformed-factless/03_accumulating_snapshot.sql` 수정 | `python3 exercises/check.py ex3` |
| Level 4 - 실행 계획 해석 (서술형) | `exercises/work/ex4_explain_plan_answer.md` 작성 | `python3 exercises/check.py ex4` |

- 채점기는 레벨의 `run.py`와 같은 순서로 앞선 SQL 파일을 먼저 실행한 뒤 채점 대상 파일을 실행합니다.
- 다른 파일 채점은 `--file 경로`, 전체 채점은 `--all`. 정답과 해설은 [`solutions/`](./solutions), [`solutions/ANSWERS.md`](./solutions/ANSWERS.md).

## 채점 기준 요약

- **ex1**: 결과 중 하나가 2026년 8월 주말의 카테고리별 매출 합계와 정확히 일치해야 합니다(카테고리 수 = 행 수).
- **ex2**: CUST_101·CUST_102 모두 `is_current = 1`이 정확히 1개, 과거 버전은 만료(`is_current = 0`), 유효기간 겹침 없음. CUST_102는 주소(city)가 바뀐 2개 이상 버전. 그리고 `is_current = 1`로 거른 SELECT가 고객당 1행을 반환해야 합니다.
- **ex3**: `AVG(fulfillment_lag_days)`를 계산한 SELECT가 테이블 실제 평균과 일치해야 합니다(`ROUND(.., 2)` 허용).
- **ex4**: 서술형이라 **자가 점검**입니다. 공백 제외 200자 이상, 그리고 조인·SCAN/SEARCH·I/O·스노우플레이크·OBT·인덱스 관점이 모두 들어갔는지만 확인합니다. 내용은 [모범 답안](./solutions/ex4_explain_plan_answer.md)과 비교하세요.
