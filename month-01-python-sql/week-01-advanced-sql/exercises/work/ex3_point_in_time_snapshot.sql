-- Week 01 Exercise 3 작업 파일
-- dim_user_scd2 에서 2026-06-01 시점에 유효했던 고객별 등급(tier)과 주소(address)를 조회하세요.
-- 출력 컬럼에 user_id, tier, address 를 포함해야 합니다.
-- 채점: python3 exercises/check.py ex3

SELECT user_id, tier, address
FROM dim_user_scd2
-- TODO: 기준일 조건을 추가하세요
;
