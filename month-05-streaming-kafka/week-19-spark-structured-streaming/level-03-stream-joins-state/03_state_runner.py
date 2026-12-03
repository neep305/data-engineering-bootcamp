#!/usr/bin/env python3
"""Week 19 - Level 3: Stream Joins & State Store 통합 러너"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = [
    ("01_stream_stream_join.py", "Level 3-01: Stream-Stream Time-Range Join"),
    ("02_state_store_rocksdb_tuning.py", "Level 3-02: RocksDB State Store"),
]


def run(script, title):
    print("\n" + "=" * 75)
    print(f"🚀 [실행 검증] {title}")
    print("=" * 75)
    r = subprocess.run([sys.executable, os.path.join(HERE, script)], env=os.environ.copy())
    ok = r.returncode == 0
    print(f"{'✅' if ok else '❌'} {title} -> {'PASS' if ok else 'FAIL'}")
    return ok


def main():
    results = [run(s, t) for s, t in SCRIPTS]
    passed = sum(results)
    print("\n" + "=" * 75)
    print(f"🏁 Level 3 검증: {passed}/{len(SCRIPTS)} 통과")
    print("=" * 75)
    assert passed == len(SCRIPTS), "Level 3 일부 실습 실패"
    print("🎉 Week 19 - Level 3 실습 완료!")


if __name__ == "__main__":
    main()
