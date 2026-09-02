#!/usr/bin/env python3
"""
Week 19 - Level 4 - 실습 03: Spark Structured Streaming 전체 실습 마스터 러너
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
        ("level-01-streaming-basics/01_streaming_read_stream.py", "Level 1-01: readStream & Micro-Batch"),
        ("level-01-streaming-basics/02_output_modes_append_complete.py", "Level 1-02: Streaming Output Modes"),
        ("level-02-window-watermark/01_tumbling_window_event_time.py", "Level 2-01: Tumbling Window Event Time"),
        ("level-02-window-watermark/02_watermark_late_data_drop.py", "Level 2-02: Watermark Late Data Drop"),
        ("level-03-stream-joins-state/01_stream_stream_join.py", "Level 3-01: Stream-Stream Joins"),
        ("level-03-stream-joins-state/02_state_store_rocksdb_tuning.py", "Level 3-02: RocksDB State Store Tuning"),
        ("level-04-exactly-once-sink/01_checkpoint_write_ahead_log.py", "Level 4-01: Checkpoint WAL Recovery"),
        ("level-04-exactly-once-sink/02_idempotent_microbatch_sink.py", "Level 4-02: Idempotent foreachBatch Sink")
    ]

    success = 0
    for rel_path, title in tasks:
        full_path = os.path.join(base_dir, rel_path)
        if run_task(full_path, title):
            success += 1

    print("\n" + "=" * 75)
    print(f"🏁 Week 19 Structured Streaming 전체 실습 검증 완료: {success}/{len(tasks)} 성공")
    print("=" * 75)

if __name__ == "__main__":
    main()
