#!/usr/bin/env python3
"""
Week 08 - Level 3 - 실습 02: 전일/평균 대비 수집 데이터 볼륨 이상치(Volume Anomaly) 탐지
"""
def check_volume_anomaly(today_count: int, historical_avg: float, threshold_pct: float = 0.3) -> bool:
    print(f"📊 [Volume Anomaly] 금일 수집량: {today_count:,}건 (과거 7일 평균: {historical_avg:,.0f}건)")
    
    lower_bound = historical_avg * (1 - threshold_pct)
    upper_bound = historical_avg * (1 + threshold_pct)

    if today_count < lower_bound:
        diff_pct = ((today_count - historical_avg) / historical_avg) * 100
        print(f"  🚨 [CRITICAL ALERT] 데이터 급감 감지! 평균 대비 {diff_pct:.1f}% 하락 (최소 허용치 {lower_bound:,.0f}건 미달)")
        return False
    elif today_count > upper_bound:
        diff_pct = ((today_count - historical_avg) / historical_avg) * 100
        print(f"  ⚠️ [WARNING] 데이터 급증 감지! 평균 대비 +{diff_pct:.1f}% 증가 (최대 허용치 {upper_bound:,.0f}건 초과)")
        return True
    else:
        print("  ✅ [NORMAL] 정상적인 데이터 볼륨 범위 내 적재 완료")
        return True

def main():
    print("=" * 70)
    print("🚀 [Level 3-02] 데이터 볼륨 이상치 감지 실습")
    print("=" * 70)
    avg_volume = 100000.0

    print("\n--- [테스트 1: 정상 수집] ---")
    check_volume_anomaly(105000, avg_volume)

    print("\n--- [테스트 2: 소스 시스템 장애로 데이터 80% 누락] ---")
    check_volume_anomaly(20000, avg_volume)

    print("\n🎉 Level 3 - 02 실습 완료!")

if __name__ == "__main__":
    main()
