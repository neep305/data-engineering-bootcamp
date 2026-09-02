#!/usr/bin/env python3
"""
Week 23 - Level 3 - 실습 02: 심각도(Severity) 기반 Slack / PagerDuty 경보 라우팅
"""
def route_incident_alert(severity: str, message: str):
    print(f"🚨 [Alert Event] Severity: '{severity}' | Message: {message}")

    if severity == "CRITICAL_P1":
        print("  📢 ➔ [PagerDuty 당직 엔지니어 긴급 호출(Phone/SMS) + Slack #de-war-room 알림]")
    elif severity == "WARNING_P2":
        print("  💬 ➔ [Slack #de-alerts 채널 노티]")
    else:
        print("  ℹ️ ➔ [Info 로그 저장]")

def main():
    print("=" * 75)
    print("🚀 [Incident Alert Router] PagerDuty & Slack 인시던트 에스컬레이션")
    print("=" * 75)

    route_incident_alert("WARNING_P2", "파이프라인 지연 25분 초과 (SLA 경고)")
    print("")
    route_incident_alert("CRITICAL_P1", "Fact 결제 테이블 데이터 유입 0건 (Data Pipeline Down!)")

    print("\n🎉 Level 3 - 02 실습 완료!")

if __name__ == "__main__":
    main()
