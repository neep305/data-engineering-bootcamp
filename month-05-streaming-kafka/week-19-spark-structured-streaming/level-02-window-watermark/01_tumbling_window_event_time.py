#!/usr/bin/env python3
"""
Week 19 - Level 2 - 실습 01: 이벤트 시간 기준 5분 텀블링 윈도우(Tumbling Window) 실시간 집계
"""
from datetime import datetime

def simulate_tumbling_window(events: list, window_minutes: int = 5):
    print("=" * 75)
    print(f"🚀 [Tumbling Window] {window_minutes}분 고정 단위 윈도우 실시간 집계")
    print("=" * 75)

    window_agg = {}
    for ev in events:
        t = datetime.fromisoformat(ev["event_time"])
        # 5분 단위 윈도우 버킷 계산
        window_start_min = (t.minute // window_minutes) * window_minutes
        w_key = f"{t.strftime('%Y-%m-%d %H')}:{window_start_min:02d}:00"

        if w_key not in window_agg:
            window_agg[w_key] = {"count": 0, "total_amount": 0}
        window_agg[w_key]["count"] += 1
        window_agg[w_key]["total_amount"] += ev["amount"]

    print("📊 [윈도우 집계 결과]:")
    print(f"{'Window Start':<20} | {'Event Count':<12} | {'Total Amount':<15}")
    print("-" * 55)
    for w, stats in sorted(window_agg.items()):
        print(f"{w:<20} | {stats['count']:<12} | {stats['total_amount']:<15,}")

def main():
    events = [
        {"event_time": "2026-08-30T10:01:20", "amount": 50000},
        {"event_time": "2026-08-30T10:04:15", "amount": 80000},
        {"event_time": "2026-08-30T10:06:50", "amount": 120000} # 다음 윈도우
    ]
    simulate_tumbling_window(events)
    print("\n🎉 Level 2 - 01 실습 완료!")

if __name__ == "__main__":
    main()
