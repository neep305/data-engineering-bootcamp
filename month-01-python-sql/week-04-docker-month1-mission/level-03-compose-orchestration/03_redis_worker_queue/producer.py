#!/usr/bin/env python3
"""
데이터 파이프라인 작업 발행자 (Producer)
"""
import os
import time
import json
import redis

def produce_tasks():
    redis_host = os.getenv("REDIS_HOST", "localhost")
    redis_port = int(os.getenv("REDIS_PORT", "6379"))
    
    r = redis.Redis(host=redis_host, port=redis_port, decode_responses=True)
    print(f"🚀 [Producer] Redis 작업 큐 연결 완료 ({redis_host}:{redis_port})")

    tasks = [
        {"task_id": "T-101", "action": "CALCULATE_DAILY_REVENUE", "date": "2026-08-30"},
        {"task_id": "T-102", "action": "AGGREGATE_USER_FUNNEL", "date": "2026-08-30"},
        {"task_id": "T-103", "action": "EXPORT_PARQUET_S3", "date": "2026-08-30"},
        {"task_id": "T-QUIT", "action": "SHUTDOWN", "date": "2026-08-30"}
    ]

    for task in tasks:
        time.sleep(1)
        r.lpush("etl_task_queue", json.dumps(task))
        print(f"📤 [Producer] 큐에 태스크 푸시 완료 -> {task['task_id']}: {task['action']}")

    print("✅ [Producer] 모든 작업 발행 완료!")

if __name__ == "__main__":
    produce_tasks()
