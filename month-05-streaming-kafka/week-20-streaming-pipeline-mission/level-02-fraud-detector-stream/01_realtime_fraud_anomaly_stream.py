#!/usr/bin/env python3
"""
Week 20 - Level 2 - 실습 01: 실시간 부정 결제(Fraud Detection) 스트리밍 필터
"""
def detect_fraud_stream(event_batch: list):
    print("=" * 75)
    print("🚨 [Real-time Fraud Detector] 실시간 이상 거래 및 어뷰징 탐지")
    print("=" * 75)

    clean_events = []
    fraud_alerts = []

    for ev in event_batch:
        amt = ev.get("amount", 0)
        # 이상 거래 룰: 음수 금액이거나 1,000,000원 이상 고액 결제
        if amt < 0:
            fraud_alerts.append({"event": ev, "reason": "NEGATIVE_AMOUNT_ATTACK"})
            print(f"  🛑 [FRAUD DETECTED] 음수 결제 공격 탐지: {ev['event_id']}")
        elif amt >= 1000000:
            fraud_alerts.append({"event": ev, "reason": "HIGH_VALUE_TRANSACTION"})
            print(f"  ⚠️ [HIGH VALUE ALERT] 100만원 초과 고액 결제: {ev['event_id']}")
            clean_events.append(ev)
        else:
            clean_events.append(ev)

    print(f"\n📊 스트림 처리 완료: 정상 {len(clean_events)}건 통과, 이상 징후 {len(fraud_alerts)}건 격리")
    return clean_events, fraud_alerts

def main():
    test_batch = [
        {"event_id": "EVT-1", "user_id": "U1", "amount": 50000},
        {"event_id": "EVT-2", "user_id": "U2", "amount": -5000},
        {"event_id": "EVT-3", "user_id": "U3", "amount": 1500000}
    ]
    detect_fraud_stream(test_batch)
    print("\n🎉 Level 2 - 01 실습 완료!")

if __name__ == "__main__":
    main()
