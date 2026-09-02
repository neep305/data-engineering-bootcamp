#!/usr/bin/env python3
"""
Week 18 - Level 1 - 실습 02: Producer Delivery Report 콜백 및 에러 핸들링
"""
def handle_delivery_result(err, msg):
    if err is not None:
        print(f"🚨 [Message Delivery Failed] 원인: {err}")
        print("  👉 재시도 큐 적재 또는 알림 발송 수행")
    else:
        print(f"✅ [Message Delivered] Partition: {msg.get('partition', 0)}, Offset: {msg.get('offset', 105)}")

def main():
    print("=" * 75)
    print("🚀 [Delivery Report Callback] 비동기 콜백을 통한 브로커 수신 확인")
    print("=" * 75)

    # 1. 성공 케이스
    print("--- [시나리오 1: 정상 수신] ---")
    handle_delivery_result(None, {"partition": 1, "offset": 501})

    # 2. 실패 케이스 (네트워크 타임아웃)
    print("\n--- [시나리오 2: 브로커 타임아웃 에러] ---")
    handle_delivery_result("RequestTimedOutException: Leader not available", {})

    print("\n🎉 Level 1 - 02 실습 완료!")

if __name__ == "__main__":
    main()
