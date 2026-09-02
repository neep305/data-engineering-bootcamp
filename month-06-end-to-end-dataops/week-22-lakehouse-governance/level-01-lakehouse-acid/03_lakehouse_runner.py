#!/usr/bin/env python3
"""
Week 22 - Level 1: Lakehouse ACID 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    l1 = __import__("01_lakehouse_acid_transactions")
    l2 = __import__("02_snapshot_commit_log")

    l1.main()
    l2.main()
    print("🎉 Week 22 - Level 1 실습 완료!")

if __name__ == "__main__":
    main()
