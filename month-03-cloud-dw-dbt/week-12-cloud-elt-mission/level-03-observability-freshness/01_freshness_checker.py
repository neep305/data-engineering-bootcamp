#!/usr/bin/env python3
"""
Week 12 - Level 3 - 실습 01: dbt Source Freshness (원천 데이터 최신성 감시)
"""
from datetime import datetime, timedelta

def check_source_freshness(latest_record_timestamp_str: str, warn_after_hours: int = 12, error_after_hours: int = 24):
    print("=" * 75)
    print("🕒 [dbt source freshness] 원천 데이터 도착 신선도 검사")
    print("=" * 75)

    latest_time = datetime.fromisoformat(latest_record_timestamp_str)
    now = datetime.now()
    age_hours = (now - latest_time).total_seconds() / 3600.0

    print(f"📌 가장 최근 수신 레코드 시각 : {latest_record_timestamp_str}")
    print(f"📌 현재 시스템 시각           : {now.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"⌛ 데이터 경과 시간 (Age)    : {age_hours:.1f} 시간 지연")

    if age_hours > error_after_hours:
        print(f"  🚨 [ERROR] 데이터가 {error_after_hours}시간 이상 갱신되지 않았습니다! (원천 수집 파이프라인 중단 의심)")
        return "ERROR"
    elif age_hours > warn_after_hours:
        print(f"  ⚠️ [WARN] 데이터 갱신이 {warn_after_hours}시간 지연 중입니다.")
        return "WARN"
    else:
        print("  🟢 [PASS] 원천 데이터가 정상적으로 신선하게 유지되고 있습니다.")
        return "PASS"

def main():
    recent = (datetime.now() - timedelta(hours=2)).strftime("%Y-%m-%d %H:%M:%S")
    stale = (datetime.now() - timedelta(hours=30)).strftime("%Y-%m-%d %H:%M:%S")

    print("\n--- [시나리오 1: 정상 수집] ---")
    check_source_freshness(recent)

    print("\n--- [시나리오 2: 30시간 파이프라인 먹통] ---")
    check_source_freshness(stale)

    print("\n🎉 Level 3 - 01 실습 완료!")

if __name__ == "__main__":
    main()
