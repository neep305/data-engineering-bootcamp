#!/usr/bin/env python3
"""
Week 15 - Level 1: Data Skew & Salting 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    sk1 = __import__("01_data_skew_detector")
    sk2 = __import__("02_salting_skew_resolver")

    sk1.main()
    sk2.main()
    print("🎉 Week 15 - Level 1 실습 완료!")

if __name__ == "__main__":
    main()
