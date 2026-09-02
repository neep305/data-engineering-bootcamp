#!/usr/bin/env python3
"""
Week 20 - Level 3 - 실습 02: End-to-End 스트리밍 지연시간(Latency) SLA 모니터링
"""
import time

def monitor_streaming_latency(event_emit_time_sec: float):
    print("=" * 75)
    print("⏱️ [Streaming Latency SLA Monitor] 이벤트 발생 ➔ 싱크 도달 지연시간 측정")
    print("=" * 75)

    sink_received_time_sec = time.time()
    latency_ms = (sink_received_time_sec - event_emit_time_sec) * 1000

    print(f"📌 이벤트 방출 시각 : {time.strftime('%H:%M:%S', time.localtime(event_emit_time_sec))}")
    print(f"📌 싱크 적재 시각   : {time.strftime('%H:%M:%S', time.localtime(sink_received_time_sec))}")
    print(f"⚡ E2E Latency      : {latency_ms:.2f} ms")

    if latency_ms < 500:
        print("  🟢 [SLA PASS] 초저지연 실시간 SLA 기준(500ms 미만) 충족!")
    else:
        print("  ⚠️ [SLA WARN] 지연시간 임계치 초과!")

def main():
    t_start = time.time() - 0.045  # 45ms 지연 시뮬레이션
    monitor_streaming_latency(t_start)
    print("\n🎉 Level 3 - 02 실습 완료!")

if __name__ == "__main__":
    main()
