#!/usr/bin/env python3
"""
Week 18 - Level 4 - 실습 01: 독약 메시지(Poison Pill) 방어 및 DLQ(Dead Letter Queue) 격리
"""
import json

def process_stream_with_dlq(raw_messages: list):
    print("=" * 75)
    print("🚀 [DLQ Pattern] 불량 메시지로 인한 컨슈머 무한 크래시 루프 방어")
    print("=" * 75)

    main_sink = []
    dlq_sink = []

    for idx, raw_bytes in enumerate(raw_messages, 1):
        try:
            # 정상 파싱 및 유효성 검증 시도
            event = json.loads(raw_bytes)
            if "event_id" not in event or float(event.get("amount", 0)) < 0:
                raise ValueError(f"비즈니스 룰 위반: {event}")
            
            main_sink.append(event)
            print(f"  🟢 [Msg #{idx}] 정상 처리 완료: {event['event_id']}")
        except Exception as ex:
            # 파이프라인 중단 없이 DLQ 토픽으로 에러 원인과 함께 우회 적재
            error_payload = {
                "raw_payload": str(raw_bytes),
                "error_reason": str(ex),
                "failed_at": "2026-08-30T15:00:00"
            }
            dlq_sink.append(error_payload)
            print(f"  🚨 [Msg #{idx} -> DLQ 격리] 원인: {ex}")

    print("-" * 75)
    print(f"✅ 처리 완료: 정상 데이터 {len(main_sink)}건 적재, DLQ 격리 {len(dlq_sink)}건 (스트리밍 무중단 유지)")
    return main_sink, dlq_sink

def main():
    messages = [
        b'{"event_id": "E101", "amount": 50000}',
        b'INVALID_CORRUPTED_JSON_DATA{{{',        # Poison Pill 1: 구문 에러
        b'{"event_id": "E102", "amount": -999}',   # Poison Pill 2: 음수 비즈니스 에러
        b'{"event_id": "E103", "amount": 120000}'
    ]
    process_stream_with_dlq(messages)
    print("\n🎉 Level 4 - 01 실습 완료!")

if __name__ == "__main__":
    main()
