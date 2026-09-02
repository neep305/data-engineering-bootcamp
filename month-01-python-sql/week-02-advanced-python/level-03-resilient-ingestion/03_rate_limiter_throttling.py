#!/usr/bin/env python3
"""
Level 3 - 실습 03: Token Bucket 알고리즘 기반 Rate Limiter (API 쓰로틀링 방지)
"""
import time

class TokenBucketRateLimiter:
    """초당 허용 요청 수(rate)와 버스트 용량(capacity)을 제어하는 속도 제한기"""
    def __init__(self, rate_per_second: float = 5.0, capacity: float = 5.0):
        self.rate = rate_per_second
        self.capacity = capacity
        self.tokens = capacity
        self.last_updated = time.time()

    def acquire(self, tokens: float = 1.0):
        """토큰이 생길 때까지 대기(Sleep) 후 소비"""
        while True:
            now = time.time()
            elapsed = now - self.last_updated
            self.last_updated = now

            # 경과 시간에 따라 토큰 리필
            self.tokens = min(self.capacity, self.tokens + elapsed * self.rate)

            if self.tokens >= tokens:
                self.tokens -= tokens
                return
            
            # 부족한 토큰만큼 대기
            needed = tokens - self.tokens
            wait_time = needed / self.rate
            time.sleep(wait_time)

def simulate_api_requests():
    print("=" * 70)
    print("🚀 [Rate Limiter] 초당 4회 제한 Token Bucket 실습 (10개 요청 발송)")
    print("=" * 70)

    limiter = TokenBucketRateLimiter(rate_per_second=4.0, capacity=4.0)

    start_time = time.time()
    for req_id in range(1, 11):
        limiter.acquire()
        current_elapsed = time.time() - start_time
        print(f"[{current_elapsed:05.2f}s] 📡 API 요청 #{req_id:02d} 발송 성공 (Rate Limit 준수)")

    total_time = time.time() - start_time
    print(f"\n📊 총 10건 요청 처리 시간: {total_time:.2f}초 (초당 평균 {10/total_time:.1f} RPS)")
    print("✅ 외부 API의 429 Too Many Requests 차단을 완벽히 방지합니다.")
    print("\n🎉 Level 3 - 03 실습 완료!")

if __name__ == "__main__":
    simulate_api_requests()
