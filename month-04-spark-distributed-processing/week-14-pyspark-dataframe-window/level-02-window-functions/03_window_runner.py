#!/usr/bin/env python3
"""
Week 14 - Level 2: Window Functions 통합 실행 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    w1 = __import__("01_window_lead_lag_rank")
    w2 = __import__("02_running_cumulative_aggregates")

    w1.main()
    w2.main()
    print("🎉 Week 14 - Level 2 실습 완료!")

if __name__ == "__main__":
    main()
