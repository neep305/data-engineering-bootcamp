#!/usr/bin/env python3
"""
Week 18 - Level 4 - 실습 02: 지수 백오프(Exponential Backoff) 재시도 토픽 설계
"""
def explain_retry_topic_architecture():
    print("=" * 75)
    print("🚀 [Retry Topic Pattern] 외부 시스템 일시 장애 시 단계별 백오프 큐")
    print("=" * 75)

    topic_hierarchy = """
    [Main Topic: orders] 
         │ (1차 실패: 외부 결제 게이트웨이 일시 503)
         ▼
    [Retry Topic 1: orders-retry-5s]   (5초 대기 후 재소비)
         │ (2차 실패)
         ▼
    [Retry Topic 2: orders-retry-30s]  (30초 대기 후 재소비)
         │ (3차 최종 실패)
         ▼
    [Dead Letter Queue: orders-dlq]    (운영자 수동 조사 및 알림)
    """
    print(topic_hierarchy)
    print("💡 이점: 메인 토픽의 파티션 소비를 블로킹(Thread.sleep)하지 않고 별도 재시도 큐로 위임하여 실시간 처리량 유지")

def main():
    explain_retry_topic_architecture()
    print("\n🎉 Level 4 - 02 실습 완료!")

if __name__ == "__main__":
    main()
