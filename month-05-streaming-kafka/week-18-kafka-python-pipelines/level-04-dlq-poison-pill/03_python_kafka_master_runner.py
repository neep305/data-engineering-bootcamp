#!/usr/bin/env python3
"""
Week 18 - Level 4 - 실습 03: Python Kafka Pipelines 전체 실습 마스터 러너

Level 1~4 의 모든 실습을 실제 localhost:9092 브로커에 대해 순차 실행하고,
각 단계의 종료 코드(assert 통과 여부)를 검증한 뒤 최종 요약 배너를 출력한다.
"""
import os
import subprocess
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

STAGES = [
    ("level-01-python-producer/03_producer_runner.py", "Level 1: 비동기 프로듀서 + Delivery Report"),
    ("level-02-python-consumer/03_consumer_runner.py", "Level 2: 수동 커밋 + 마이크로 배치 폴링"),
    ("level-03-idempotent-transactions/03_transaction_runner.py", "Level 3: 멱등성 + Exactly-Once 트랜잭션"),
    ("level-04-dlq-poison-pill/01_dlq_poison_pill_handler.py", "Level 4-01: DLQ 독약 메시지 격리"),
    ("level-04-dlq-poison-pill/02_retry_backoff_queue.py", "Level 4-02: 지수 백오프 재시도 큐"),
]


def run_stage(rel_path, title):
    print("\n" + "=" * 75)
    print(f"🚀 [실행 검증] {title}")
    print("=" * 75)
    result = subprocess.run(
        [sys.executable, os.path.join(BASE_DIR, rel_path)],
        capture_output=True, text=True,
    )
    print(result.stdout, end="")
    if result.returncode != 0:
        print("⚠️ STDERR:\n" + result.stderr)
    return result.returncode == 0


def main():
    print("=" * 75)
    print("🚀 [Week 18 마스터 러너] Python Kafka 파이프라인 전 과정 통합 검증")
    print("=" * 75)

    results = []
    for rel_path, title in STAGES:
        ok = run_stage(rel_path, title)
        results.append((title, ok))
        assert ok, f"단계 실패: {title}"

    passed = sum(1 for _, ok in results if ok)
    print("\n" + "=" * 75)
    print(f"🏁 Week 18 전체 실습 검증 완료: {passed}/{len(results)} 단계 통과")
    for title, ok in results:
        print(f"   {'✅' if ok else '❌'} {title}")
    print("=" * 75)
    assert passed == len(results), "일부 단계 실패"
    print("🎉🎉🎉 축하합니다! Week 18 - Python Kafka 파이프라인 마스터 완료! 🎉🎉🎉")


if __name__ == "__main__":
    main()
