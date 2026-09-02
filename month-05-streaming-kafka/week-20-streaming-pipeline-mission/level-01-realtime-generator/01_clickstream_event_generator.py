#!/usr/bin/env python3
"""
Week 20 - Level 1 - 실습 01: 실시간 클릭스트림 및 결제 이벤트 생성기
"""
import json
import time
from datetime import datetime

def generate_live_event_stream(num_events: int = 5) -> list:
    events = []
    print(f"📡 [Event Stream Generator] {num_events}개 실시간 이벤트 스트림 방출...")

    for i in range(1, num_events + 1):
        event = {
            "event_id": f"LIVE-EVT-{i:04d}",
            "user_id": f"USER-{100 + (i % 3)}",
            "amount": 25000 * i if i != 4 else -100, # 4번은 이상치
            "event_type": "PAYMENT" if i % 2 == 0 else "CLICK",
            "timestamp": datetime.now().isoformat()
        }
        events.append(event)
        print(f"  📤 [Emit]: {event['event_id']} ({event['event_type']}, {event['user_id']})")
    return events

def main():
    print("=" * 70)
    print("🚀 [Level 1-01] 실시간 이벤트 스트림 생성")
    print("=" * 70)
    generate_live_event_stream()
    print("🎉 Level 1 - 01 실습 완료!")

if __name__ == "__main__":
    main()
