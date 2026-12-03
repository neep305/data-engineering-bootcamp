#!/usr/bin/env python3
"""Week 19 - Level 4 - 실습 03: Week 19 Structured Streaming 마스터 러너"""
import os
import subprocess
import sys

WEEK_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 각 레벨 러너 + Level 4 스크립트를 독립 프로세스로 실행 (SparkSession 격리)
STAGES = [
    ("level-01-streaming-basics/03_streaming_basics_runner.py", "Level 1: Streaming Basics & Output Modes"),
    ("level-02-window-watermark/03_watermark_runner.py", "Level 2: Window & Watermark"),
    ("level-03-stream-joins-state/03_state_runner.py", "Level 3: Stream Joins & RocksDB State"),
    ("level-04-exactly-once-sink/01_checkpoint_write_ahead_log.py", "Level 4-01: Checkpoint & WAL Recovery"),
    ("level-04-exactly-once-sink/02_idempotent_microbatch_sink.py", "Level 4-02: Idempotent foreachBatch Sink"),
]


def run_stage(rel_path, title):
    print("\n" + "#" * 75)
    print(f"🚀 [STAGE] {title}")
    print("#" * 75)
    r = subprocess.run([sys.executable, os.path.join(WEEK_ROOT, rel_path)], env=os.environ.copy())
    ok = r.returncode == 0
    print(f"{'✅' if ok else '❌'} {title} -> {'PASS' if ok else 'FAIL'}")
    return ok


def main():
    print("=" * 75)
    print("🚀 [Week 19 마스터 러너] Spark Structured Streaming 전체 실습 E2E 검증")
    print("   (REAL Kafka localhost:9092 + REAL pyspark 3.5.1)")
    print("=" * 75)

    results = [(t, run_stage(p, t)) for p, t in STAGES]
    passed = sum(ok for _, ok in results)

    print("\n" + "=" * 75)
    print("📊 [Grand Summary]")
    for title, ok in results:
        print(f"   {'✅ PASS' if ok else '❌ FAIL'}  {title}")
    print(f"🏁 총 {passed}/{len(STAGES)} 스테이지 통과")
    print("=" * 75)

    assert passed == len(STAGES), "일부 스테이지 실패 — 위 로그를 확인하세요"
    print("\n" + "🎉" * 20)
    print("🎉 Week 19 - Spark Structured Streaming 전체 실습 완료! (All Green)")
    print("🎉" * 20)


if __name__ == "__main__":
    main()
