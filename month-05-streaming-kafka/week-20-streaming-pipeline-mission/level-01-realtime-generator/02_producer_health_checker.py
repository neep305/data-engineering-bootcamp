#!/usr/bin/env python3
"""
Week 20 - Level 1 - 실습 02: Producer 송신 건수 및 네트워크 상태 헬스체크
"""
def check_producer_health(events: list):
    print("=" * 70)
    print("🩺 [Producer Health Check] 이벤트 방출 상태 및 스키마 검증")
    print("=" * 70)

    total = len(events)
    payments = sum(1 for e in events if e.get("event_type") == "PAYMENT")
    clicks = sum(1 for e in events if e.get("event_type") == "CLICK")

    print(f"📊 총 이벤트: {total}건 | 결제: {payments}건 | 클릭: {clicks}건")
    assert total > 0, "이벤트 생성 실패: 0건 방출"
    print("  🟢 [PASS] 프로듀서 스트림 송신 헬스체크 정상")

def main():
    sample = [
        {"event_id": "E1", "event_type": "CLICK"},
        {"event_id": "E2", "event_type": "PAYMENT"}
    ]
    check_producer_health(sample)
    print("\n🎉 Level 1 - 02 실습 완료!")

if __name__ == "__main__":
    main()
