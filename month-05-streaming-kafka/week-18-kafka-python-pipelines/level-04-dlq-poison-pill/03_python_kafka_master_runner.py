#!/usr/bin/env python3
"""
Week 18 - Level 4 - 실습 03: Python Kafka Pipelines 전체 실습 마스터 러너
"""
import subprocess
import sys
import os

def run_task(path, title):
    print("\n" + "=" * 75)
    print(f"🚀 [실행 검증] {title}")
    print("=" * 75)
    result = subprocess.run([sys.executable, path], capture_output=True, text=True)
    print(result.stdout)
    if result.stderr:
        print(f"⚠️ Stderr: {result.stderr}")
    return result.returncode == 0

def main():
    base_dir = os.path.dirname(os.path.dirname(__file__))
    tasks = [
        ("level-01-python-producer/01_fast_async_producer.py", "Level 1-01: Python Async Producer"),
        ("level-01-python-producer/02_delivery_callback_error.py", "Level 1-02: Delivery Report Callback"),
        ("level-02-python-consumer/01_manual_commit_sync_async.py", "Level 2-01: Manual Offset Commit"),
        ("level-02-python-consumer/02_batch_poll_processing.py", "Level 2-02: Batch Poll Processing"),
        ("level-03-idempotent-transactions/01_idempotent_producer_internals.py", "Level 3-01: Idempotent Producer Internals"),
        ("level-03-idempotent-transactions/02_transactional_produce_consume.py", "Level 3-02: Exactly-Once Transactions"),
        ("level-04-dlq-poison-pill/01_dlq_poison_pill_handler.py", "Level 4-01: DLQ Poison Pill Isolation"),
        ("level-04-dlq-poison-pill/02_retry_backoff_queue.py", "Level 4-02: Retry Backoff Queues")
    ]

    success = 0
    for rel_path, title in tasks:
        full_path = os.path.join(base_dir, rel_path)
        if run_task(full_path, title):
            success += 1

    print("\n" + "=" * 75)
    print(f"🏁 Week 18 Python Kafka 파이프라인 전체 실습 검증 완료: {success}/{len(tasks)} 성공")
    print("=" * 75)

if __name__ == "__main__":
    main()
