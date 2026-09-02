#!/usr/bin/env python3
"""
Week 06 - Level 3 - 실습 01: Airflow 실행 날짜 컨텍스트 (Logical Date vs Data Interval Start/End)
"""
from datetime import datetime, timedelta

def demonstrate_airflow_dates(logical_date_str: str = "2026-08-30 00:00:00", schedule_interval_hours: int = 24):
    print("=" * 75)
    print("🚀 [Airflow Date Context] 실행 날짜와 데이터 구간(Data Interval)의 관계")
    print("=" * 75)

    logical_date = datetime.fromisoformat(logical_date_str)
    data_interval_start = logical_date
    data_interval_end = logical_date + timedelta(hours=schedule_interval_hours)
    # 실제 Airflow 스케줄러가 DAG를 트리거하는 실제 실행 시각은 data_interval_end 시점입니다!
    actual_run_time = data_interval_end + timedelta(minutes=1)

    print(f"📅 [1] 논리적 실행 기준일 (logical_date / ds) : {logical_date.strftime('%Y-%m-%d')}")
    print(f"📦 [2] 처리 대상 데이터 시작 (data_interval_start) : {data_interval_start.isoformat()}")
    print(f"📦 [3] 처리 대상 데이터 종료 (data_interval_end)   : {data_interval_end.isoformat()}")
    print(f"⏰ [4] 스케줄러 실제 DAG 트리거 시각              : {actual_run_time.isoformat()}")
    print("-" * 75)
    print("💡 핵심: Airflow는 '2026-08-30' 배치를 2026-08-30일이 끝나는 '2026-08-31 00:00:00'에 실행합니다.")
    print("   따라서 쿼리의 WHERE 절에는 반드시 {{ data_interval_start }}와 {{ data_interval_end }}를 매크로로 써야 합니다.")

    # Jinja 템플릿 SQL 예시
    templated_sql = f"""
    -- Airflow가 주입하는 멱등적 증분 쿼리
    SELECT order_id, amount, ordered_at 
    FROM raw_orders 
    WHERE ordered_at >= '{data_interval_start.strftime('%Y-%m-%d %H:%M:%S')}'
      AND ordered_at <  '{data_interval_end.strftime('%Y-%m-%d %H:%M:%S')}';
    """
    print("\n📄 렌더링된 SQL:")
    print(templated_sql.strip())

def main():
    demonstrate_airflow_dates()
    print("\n🎉 Level 3 - 01 실습 완료!")

if __name__ == "__main__":
    main()
