#!/usr/bin/env python3
"""
Week 15 - Level 3: Partition Strategy & Bucketing 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    p1 = __import__("01_repartition_vs_coalesce")
    p2 = __import__("02_bucketing_table_writer")

    p1.main()
    p2.main()
    print("🎉 Week 15 - Level 3 실습 완료!")

if __name__ == "__main__":
    main()
