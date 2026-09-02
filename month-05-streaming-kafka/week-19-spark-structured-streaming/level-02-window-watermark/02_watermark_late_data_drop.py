#!/usr/bin/env python3
"""
Week 19 - Level 2 - 실습 02: 워터마크(Watermarking)를 통한 지연 데이터 허용 및 상태 메모리 정리
"""
from datetime import datetime, timedelta

def simulate_watermark_late_data(watermark_minutes: int = 10):
    print("=" * 75)
    print(f"🚀 [Spark Watermark] withWatermark('timestamp', '{watermark_minutes} minutes')")
    print("=" * 75)

    # 현재 엔진이 관측한 최대 이벤트 시간 (Max Event Time)
    max_event_time = datetime.fromisoformat("2026-08-30T10:30:00")
    # 워터마크 기준선 = Max Event Time - 10분 = 10:20:00
    watermark_threshold = max_event_time - timedelta(minutes=watermark_minutes)

    print(f"📌 최신 관측 이벤트 시각  : {max_event_time.strftime('%H:%M:%S')}")
    print(f"🌊 현재 워터마크 기준선   : {watermark_threshold.strftime('%H:%M:%S')} (이 이전 데이터는 폐기 대상)")
    print("-" * 75)

    incoming_events = [
        {"id": "E1", "time": "2026-08-30T10:25:00", "desc": "5분 지연 도착 (워터마크 이후)"},
        {"id": "E2", "time": "2026-08-30T10:15:00", "desc": "15분 지연 도착 (워터마크 이전 - 극심한 지연)"}
    ]

    for ev in incoming_events:
        ev_time = datetime.fromisoformat(ev["time"])
        if ev_time >= watermark_threshold:
            print(f"  🟢 [{ev['id']}] {ev['desc']} ➔ 집계 상태에 정상 반영 (ACCEPTED)")
        else:
            print(f"  🛑 [{ev['id']}] {ev['desc']} ➔ 워터마크 기준선 초과로 즉시 폐기 (DROPPED - OOM 방지)")

def main():
    simulate_watermark_late_data()
    print("\n🎉 Level 2 - 02 실습 완료!")

if __name__ == "__main__":
    main()
