#!/usr/bin/env python3
"""
Week 18 - Level 2: Python Consumer 통합 러너 (실습 01 + 02 실제 브로커 실행)
"""
import os
import sys


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, script_dir)

    c1 = __import__("01_manual_commit_sync_async")
    c2 = __import__("02_batch_poll_processing")

    c1.main()
    c2.main()

    print("\n" + "=" * 75)
    print("🎉 Week 18 - Level 2 실습 완료! (수동 커밋 + 마이크로 배치 폴링)")
    print("=" * 75)


if __name__ == "__main__":
    main()
