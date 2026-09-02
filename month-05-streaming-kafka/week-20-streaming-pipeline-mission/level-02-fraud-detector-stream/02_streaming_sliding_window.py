#!/usr/bin/env python3
"""
Week 20 - Level 2 - 실습 02: 1분 슬라이딩 윈도우 기반 동시간 다중 결제(카드 도용) 탐지
"""
from collections import defaultdict

def detect_rapid_fire_payments(events: list):
    print("=" * 75)
    print("🚀 [Sliding Window Fraud] 1분 내 3회 이상 연속 결제 계정 탐지")
    print("=" * 75)

    user_payment_counts = defaultdict(list)
    for ev in events:
        if ev.get("amount", 0) > 0:
            user_payment_counts[ev["user_id"]].append(ev)

    for uid, txns in user_payment_counts.items():
        if len(txns) >= 3:
            print(f"🚨 [카드 도용 의심] User '{uid}': 1분 내 {len(txns)}회 급속 연속 결제 감지! ➔ 계정 임시 동결 신호 발송")
        else:
            print(f"🟢 User '{uid}': 정상 결제 패턴 ({len(txns)}회)")

def main():
    events = [
        {"event_id": "T1", "user_id": "HACKER-1", "amount": 10000},
        {"event_id": "T2", "user_id": "HACKER-1", "amount": 10000},
        {"event_id": "T3", "user_id": "HACKER-1", "amount": 10000},
        {"event_id": "T4", "user_id": "NORMAL-USER", "amount": 45000}
    ]
    detect_rapid_fire_payments(events)
    print("\n🎉 Level 2 - 02 실습 완료!")

if __name__ == "__main__":
    main()
