#!/usr/bin/env python3
"""
Week 15 - Level 2: Join Optimization 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    j1 = __import__("01_broadcast_hash_join")
    j2 = __import__("02_sort_merge_join_analysis")

    j1.main()
    j2.main()
    print("🎉 Week 15 - Level 2 실습 완료!")

if __name__ == "__main__":
    main()
