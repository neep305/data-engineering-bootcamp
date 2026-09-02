#!/usr/bin/env python3
"""
Week 21 - Level 3: Serving & Reconciliation 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    r1 = __import__("01_realtime_serving_layer")
    r2 = __import__("02_reconciliation_engine")

    r1.main()
    r2.main()
    print("🎉 Week 21 - Level 3 실습 완료!")

if __name__ == "__main__":
    main()
