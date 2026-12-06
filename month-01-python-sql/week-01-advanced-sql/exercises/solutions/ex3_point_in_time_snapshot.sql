-- Week 01 Exercise 3 정답: 2026-06-01 시점 고객 등급/주소 스냅샷 (SCD Type 2 Point-in-Time)
-- 핵심: 유효 기간 [start_date, end_date] 사이에 기준일이 포함된 버전만 고르면
--       고객당 정확히 1개 버전이 선택됩니다. is_current 플래그는 '현재'만 의미하므로 쓰지 않습니다.
SELECT
    user_id,
    user_name,
    tier,
    address,
    start_date,
    end_date
FROM dim_user_scd2
WHERE '2026-06-01' BETWEEN start_date AND end_date
ORDER BY user_id;
