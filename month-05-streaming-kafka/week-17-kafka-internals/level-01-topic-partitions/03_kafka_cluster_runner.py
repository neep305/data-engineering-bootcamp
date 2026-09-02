#!/usr/bin/env python3
"""
Week 17 - Level 1: Topic & Partitions 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    k1 = __import__("01_topic_partition_isr_model")
    k2 = __import__("02_offset_commit_semantics")

    k1.main()
    k2.main()
    print("🎉 Week 17 - Level 1 실습 완료!")

if __name__ == "__main__":
    main()
