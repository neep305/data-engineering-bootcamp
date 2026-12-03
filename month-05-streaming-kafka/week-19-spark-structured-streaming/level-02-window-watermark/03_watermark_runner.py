#!/usr/bin/env python3
"""Week 19 - Level 2: Window & Watermark 통합 러너"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = [
    ("01_tumbling_window_event_time.py", "Level 2-01: Tumbling Window (event-time)"),
    ("02_watermark_late_data_drop.py", "Level 2-02: Watermark Late-Data Drop"),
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
    print(f"🏁 Level 2 검증: {passed}/{len(SCRIPTS)} 통과")
    print("=" * 75)
    assert passed == len(SCRIPTS), "Level 2 일부 실습 실패"
    print("🎉 Week 19 - Level 2 실습 완료!")


if __name__ == "__main__":
    main()
