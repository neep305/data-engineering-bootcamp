#!/usr/bin/env python3
"""
Week 19 - Level 4 - 실습 01: Checkpoint & Write-Ahead Log (WAL) 장애 복구 원리
"""
import os
import json

def simulate_checkpoint_recovery(checkpoint_dir: str = "/tmp/spark_streaming_checkpoint"):
    print("=" * 75)
    print(f"🚀 [Streaming Checkpointing] '{checkpoint_dir}' 기반 장애 복구")
    print("=" * 75)

    os.makedirs(os.path.join(checkpoint_dir, "offsets"), exist_ok=True)
    os.makedirs(os.path.join(checkpoint_dir, "commits"), exist_ok=True)

    # 1. 마이크로 배치 5번 오프셋 및 커밋 기록
    offset_file = os.path.join(checkpoint_dir, "offsets", "5")
    commit_file = os.path.join(checkpoint_dir, "commits", "5")

    with open(offset_file, "w") as f:
        json.dump({"orders-topic": {"0": 1500, "1": 1480}}, f)
    with open(commit_file, "w") as f:
        json.dump({"status": "SUCCESS"}, f)

    print("💾 [WAL Write] Batch #5 오프셋(Kafka Partition 0:1500, 1:1480) 및 커밋 로그 영구 저장 완료")

    # 2. 크래시 후 재시작 시 복구 시뮬레이션
    print("💥 [Crash Simulation] 스트리밍 애플리케이션 불의의 다운 발생!")
    print("🔄 [Restart Recovery] Checkpoint 디렉터리 스캔 -> 마지막 정상 커밋 Batch #5 발견 -> 오프셋 1500부터 정확히 재개!")

def main():
    simulate_checkpoint_recovery()
    print("\n🎉 Level 4 - 01 실습 완료!")

if __name__ == "__main__":
    main()
