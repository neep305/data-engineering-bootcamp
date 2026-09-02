#!/usr/bin/env python3
"""
Week 18 - Level 2: Python Consumer 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    c1 = __import__("01_manual_commit_sync_async")
    c2 = __import__("02_batch_poll_processing")

    c1.main()
    c2.main()
    print("🎉 Week 18 - Level 2 실습 완료!")

if __name__ == "__main__":
    main()
