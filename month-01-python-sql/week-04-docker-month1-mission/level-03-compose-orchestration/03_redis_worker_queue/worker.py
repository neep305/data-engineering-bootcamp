#!/usr/bin/env python3
"""
데이터 파이프라인 분산 작업 처리자 (Worker)
"""
import os
import time
import json
import redis

def run_worker():
    redis_host = os.getenv("REDIS_HOST", "localhost")
    redis_port = int(os.getenv("REDIS_PORT", "6379"))
    
    r = redis.Redis(host=redis_host, port=redis_port, decode_responses=True)
    print(f"👷 [Worker] Redis 작업 큐 대기 시작 ({redis_host}:{redis_port})")

    while True:
        # Blocking Pop: 작업이 들어올 때까지 대기
        item = r.brpop("etl_task_queue", timeout=5)
        if item is None:
            continue
        
        _, payload = item
        task = json.loads(payload)
        
        if task.get("action") == "SHUTDOWN":
            print("🛑 [Worker] 종료 시그널 수신 -> 워커를 안전하게 종료합니다.")
            break
        
        print(f"⚡ [Worker] 작업 수신 처리 시작 -> {task['task_id']} ({task['action']})")
        time.sleep(0.8) # 작업 처리 시뮬레이션
        print(f"✅ [Worker] 작업 처리 완료 -> {task['task_id']}")

if __name__ == "__main__":
    run_worker()
