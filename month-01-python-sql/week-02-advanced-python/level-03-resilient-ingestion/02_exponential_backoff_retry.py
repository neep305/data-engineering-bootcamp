#!/usr/bin/env python3
"""
Level 3 - 실습 02: 지수 백오프(Exponential Backoff) 및 Full Jitter 재시도 메커니즘
"""
import time
import random
from typing import Callable, Any

def resilient_retry_with_backoff(
    func: Callable[..., Any], 
    max_retries: int = 4, 
    base_delay: float = 0.5, 
    max_delay: float = 10.0
) -> Any:
    """일시적 장애(Transient Failure) 극복을 위한 지수 백오프 + Jitter 재시도 데코레이터/함수"""
    for attempt in range(1, max_retries + 1):
        try:
            return func(attempt)
        except Exception as ex:
            if attempt == max_retries:
                print(f"🚨 [Fatal] 최대 재시도 횟수({max_retries}회) 초과! 최종 에러: {ex}")
                raise

            # 지수 백오프 계산: base_delay * 2^(attempt-1)
            exponential = base_delay * (2 ** (attempt - 1))
            # Full Jitter 적용 (동시 요청 병목 및 Thundering Herd 방지)
            sleep_time = min(max_delay, random.uniform(0, exponential))

            print(f"⚠️ [Retry #{attempt}] 에러 감지 ({ex}) -> {sleep_time:.3f}초 대기 후 재시도...")
            time.sleep(sleep_time)

def unreliable_external_api_call(attempt: int) -> dict:
    """간헐적으로 실패하는 외부 API 시뮬레이션 (3회차에 성공)"""
    print(f"📡 외부 API 호출 중... (시도 번호: {attempt})")
    if attempt < 3:
        raise ConnectionResetError(f"HTTP 503 Server Unavailable (Transient Network Glitch on attempt {attempt})")
    return {"status": "SUCCESS", "message": "데이터 정상 수신 완료", "records_count": 150}

def main():
    print("=" * 70)
    print("🚀 [Exponential Backoff] 탄력적 재시도 파이프라인 실습")
    print("=" * 70)

    try:
        result = resilient_retry_with_backoff(
            func=unreliable_external_api_call,
            max_retries=4,
            base_delay=0.5
        )
        print(f"\n✅ 최종 수집 결과: {result}")
    except Exception as e:
        print(f"\n❌ 파이프라인 실패: {e}")

    print("\n🎉 Level 3 - 02 실습 완료!")

if __name__ == "__main__":
    main()
