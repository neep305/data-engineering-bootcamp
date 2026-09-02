#!/usr/bin/env python3
"""
Week 21 - Level 1 - 실습 02: 하이브리드 이벤트 라우터 (Real-time Stream vs Daily Batch S3)
"""
import json

def route_hybrid_event(event: dict):
    # 이벤트 우선순위/성격에 따라 실시간 토픽 vs S3 스테이징으로 분기
    event_type = event.get("event_type", "LOG")
    
    if event_type in ["PAYMENT", "SECURITY_ALERT"]:
        # 실시간 처리가 필요한 중요 이벤트 -> Kafka Speed Layer
        dest = "kafka://topic.speed.critical_events"
        latency = "< 500ms"
    else:
        # 대용량 로그/통계 -> S3 Batch Layer
        dest = "s3://de-lakehouse-raw/batch_staging/"
        latency = "1 hour batch"

    print(f"🔀 [Event Router] ID: {event['event_id']:<10} | Type: {event_type:<15} ➔ 대상: {dest} (SLA: {latency})")
    return dest

def main():
    print("=" * 75)
    print("🚀 [Hybrid Event Router] 이벤트 성격에 따른 스트림/배치 이원화 라우팅")
    print("=" * 75)

    events = [
        {"event_id": "EVT-01", "event_type": "PAYMENT", "user_id": "U1"},
        {"event_id": "EVT-02", "event_type": "PAGE_VIEW", "user_id": "U2"},
        {"event_id": "EVT-03", "event_type": "SECURITY_ALERT", "user_id": "U1"}
    ]

    for e in events:
        route_hybrid_event(e)

    print("\n🎉 Level 1 - 02 실습 완료!")

if __name__ == "__main__":
    main()
