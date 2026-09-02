#!/usr/bin/env python3
"""
Week 17 - Level 3: Consumer Rebalance 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    reb1 = __import__("01_consumer_group_rebalance")
    reb2 = __import__("02_partition_assignor_strategy")

    reb1.main()
    reb2.main()
    print("🎉 Week 17 - Level 3 실습 완료!")

if __name__ == "__main__":
    main()
