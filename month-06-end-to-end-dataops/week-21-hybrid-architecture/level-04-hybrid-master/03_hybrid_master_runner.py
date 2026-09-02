#!/usr/bin/env python3
"""
Week 21 - Level 4 - 실습 03: Hybrid Architecture 전체 실습 마스터 러너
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
        ("level-01-event-router/02_hybrid_event_router.py", "Level 1-02: Hybrid Event Router"),
        ("level-02-speed-batch-merge/03_hybrid_merge_runner.py", "Level 2-03: Hybrid Serving View"),
        ("level-03-reconciliation/01_realtime_serving_layer.py", "Level 3-01: Realtime Serving Layer"),
        ("level-03-reconciliation/02_reconciliation_engine.py", "Level 3-02: Reconciliation Engine"),
        ("level-04-hybrid-master/01_e2e_hybrid_pipeline.py", "Level 4-01: E2E Hybrid Pipeline"),
        ("level-04-hybrid-master/02_backfill_stream_coordination.py", "Level 4-02: Backfill Stream Coordination")
    ]

    success = 0
    for rel_path, title in tasks:
        full_path = os.path.join(base_dir, rel_path)
        if run_task(full_path, title):
            success += 1

    print("\n" + "=" * 75)
    print(f"🏁 Week 21 Hybrid Architecture 전체 실습 검증 완료: {success}/{len(tasks)} 성공")
    print("=" * 75)

if __name__ == "__main__":
    main()
