#!/usr/bin/env python3
"""
Level 3 - 실습 02: 지수 백오프(Exponential Backoff) 및 Full Jitter 재시도 메커니즘

[Week 02 Exercise 3 정답] 4xx 클라이언트 에러는 즉시 중단, 5xx/네트워크 타임아웃만 재시도
"""
import time
import random
import re
from typing import Callable, Any, Optional


class NonRetryableError(Exception):
    """재시도해도 결과가 바뀌지 않는 클라이언트 오류(4xx)"""


def extract_status_code(ex: Exception) -> Optional[int]:
    """예외에서 HTTP 상태 코드를 추출 (requests.HTTPError, status_code 속성, 'HTTP 404' 메시지 지원)"""
    code = getattr(ex, "status_code", None)
    if code is None:
        response = getattr(ex, "response", None)
        code = getattr(response, "status_code", None)
    if code is None:
        match = re.search(r"\bHTTP\s+(\d{3})\b", str(ex))
        code = int(match.group(1)) if match else None
    return int(code) if code is not None else None


def is_retryable(ex: Exception) -> bool:
    """5xx, 429(Too Many Requests), 타임아웃/연결 오류만 재시도 대상"""
    code = extract_status_code(ex)
    if code is not None:
        return code >= 500 or code == 429
    return isinstance(ex, (TimeoutError, ConnectionError, OSError))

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
            if not is_retryable(ex):
                print(f"⛔ [Abort] 재시도 불가 에러 ({ex}) -> 즉시 중단")
                raise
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

    # 4xx 시나리오: 재시도 없이 즉시 실패해야 함
    def bad_request_call(attempt: int) -> dict:
        print(f"📡 잘못된 파라미터로 API 호출 (시도 번호: {attempt})")
        raise NonRetryableError("HTTP 400 Bad Request (invalid query parameter)")

    try:
        resilient_retry_with_backoff(func=bad_request_call, max_retries=4, base_delay=0.5)
    except NonRetryableError as e:
        print(f"✅ 4xx 에러는 1회 시도 후 즉시 중단됨: {e}")

    print("\n🎉 Level 3 - 02 실습 완료!")

if __name__ == "__main__":
    main()
