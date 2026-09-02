#!/usr/bin/env python3
"""
Week 16 - Level 3: Distributed Data Quality 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    dq1 = __import__("01_distributed_quality_suite")
    dq2 = __import__("02_anomaly_reporter")

    dq1.main()
    dq2.main()
    print("🎉 Week 16 - Level 3 실습 완료!")

if __name__ == "__main__":
    main()
