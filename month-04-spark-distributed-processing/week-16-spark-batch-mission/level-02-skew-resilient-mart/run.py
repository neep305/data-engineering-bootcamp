#!/usr/bin/env python3
"""
Week 16 - Level 2: Skew Resilient Mart & SQL Analytics 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    t1 = __import__("01_skew_resilient_mart_transform")
    t2 = __import__("02_spark_sql_analytics")

    t1.main()
    t2.main()
    print("🎉 Week 16 - Level 2 실습 완료!")

if __name__ == "__main__":
    main()
