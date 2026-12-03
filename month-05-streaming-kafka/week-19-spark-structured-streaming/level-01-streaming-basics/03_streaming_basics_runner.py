#!/usr/bin/env python3
"""Week 19 - Level 1: Streaming Basics 통합 러너"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = [
    ("01_streaming_read_stream.py", "Level 1-01: readStream & Micro-Batch"),
    ("02_output_modes_append_complete.py", "Level 1-02: Output Modes (Append/Complete/Update)"),
]


def run(script, title):
    print("\n" + "=" * 75)
    print(f"🚀 [실행 검증] {title}")
    print("=" * 75)
    # SparkSession 격리를 위해 각 스크립트를 독립 프로세스로 실행
    r = subprocess.run([sys.executable, os.path.join(HERE, script)], env=os.environ.copy())
    ok = r.returncode == 0
    print(f"{'✅' if ok else '❌'} {title} -> {'PASS' if ok else 'FAIL'}")
    return ok


def main():
    results = [run(s, t) for s, t in SCRIPTS]
    passed = sum(results)
    print("\n" + "=" * 75)
    print(f"🏁 Level 1 검증: {passed}/{len(SCRIPTS)} 통과")
    print("=" * 75)
    assert passed == len(SCRIPTS), "Level 1 일부 실습 실패"
    print("🎉 Week 19 - Level 1 실습 완료!")


if __name__ == "__main__":
    main()
