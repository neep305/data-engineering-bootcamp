#!/usr/bin/env python3
"""
Week 18 - Level 1: Python Producer 통합 러너 (실습 01 + 02 실제 브로커 실행)
"""
import os
import sys


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, script_dir)

    p1 = __import__("01_fast_async_producer")
    p2 = __import__("02_delivery_callback_error")

    p1.main()
    p2.main()

    print("\n" + "=" * 75)
    print("🎉 Week 18 - Level 1 실습 완료! (비동기 프로듀서 + Delivery Report)")
    print("=" * 75)


if __name__ == "__main__":
    main()
