#!/usr/bin/env python3
"""
Week 21 - Level 3 - 실습 02: 배치 완료 시 스피드 레이어 중복 제거 보정 엔진 (Reconciliation)
"""
def reconcile_speed_layer(batch_cut_time: str, speed_events: list):
    print("=" * 75)
    print(f"🔄 [Reconciliation Engine] 배치 확정 시각 '{batch_cut_time}' 이전 실시간 상태 만료 정리")
    print("=" * 75)

    remaining_speed_events = []
    purged_count = 0

    for ev in speed_events:
        if ev["event_time"] <= batch_cut_time:
            purged_count += 1
            print(f"  🧹 [Purged] 배치 마스터에 흡수 완료되어 스피드 레이어에서 제거: {ev['event_id']}")
        else:
            remaining_speed_events.append(ev)
            print(f"  ⏳ [Retained] 아직 배치에 미반영된 최신 실시간 이벤트: {ev['event_id']}")

    print(f"\n✅ 보정 완료: {purged_count}건 중복 방지 만료, {len(remaining_speed_events)}건 실시간 스트림 유지")
    return remaining_speed_events

def main():
    speed_events = [
        {"event_id": "EVT-1", "event_time": "2026-08-30 23:00:00"},
        {"event_id": "EVT-2", "event_time": "2026-08-30 23:59:00"},
        {"event_id": "EVT-3", "event_time": "2026-08-31 00:05:00"}
    ]
    reconcile_speed_layer("2026-08-31 00:00:00", speed_events)
    print("\n🎉 Level 3 - 02 실습 완료!")

if __name__ == "__main__":
    main()
