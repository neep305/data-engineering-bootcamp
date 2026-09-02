#!/usr/bin/env python3
"""
Week 18 - Level 3 - 실습 01: 멱등성 프로듀서(Idempotent Producer)의 내부 중복 제거 메커니즘
"""
def explain_idempotent_producer():
    print("=" * 75)
    print("🚀 [Idempotent Producer Internals] 네트워크 재전송 시 브로커 레벨 중복 제거")
    print("=" * 75)

    flow = """
    1. 프로듀서 초기화 시 브로커로부터 고유한 PID(Producer ID: 1042) 발급
    2. 각 파티션에 메시지를 보낼 때마다 단조 증가하는 Sequence Number(Seq: 0, 1, 2...) 부여
    3. 네트워크 장애로 ACK가 유실되어 프로듀서가 Seq: 1 메시지를 재전송(Retry)함
    4. 브로커는 이미 기록된 PID:1042, Seq:1 번호를 보고 중복(Duplicate)임을 감지하여 **디스크에 추가 기록 없이 즉시 성공 ACK만 반환**!
    """
    print(flow)
    print("🛡️ 활성화 설정: `enable.idempotence = true` (Kafka 3.0+ 기본값)")
    print("✨ 효과: 네트워크 순서 뒤바뀜 방지(max.in.flight.requests.per.connection<=5) 및 완벽한 중복 방지")

def main():
    explain_idempotent_producer()
    print("\n🎉 Level 3 - 01 실습 완료!")

if __name__ == "__main__":
    main()
