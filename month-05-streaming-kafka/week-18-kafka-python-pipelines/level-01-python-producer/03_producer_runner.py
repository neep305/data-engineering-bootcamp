#!/usr/bin/env python3
"""
Week 18 - Level 1: Python Producer 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    p1 = __import__("01_fast_async_producer")
    p2 = __import__("02_delivery_callback_error")

    p1.main()
    p2.main()
    print("🎉 Week 18 - Level 1 실습 완료!")

if __name__ == "__main__":
    main()
