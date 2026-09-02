#!/usr/bin/env python3
"""
Week 13 - Level 1: RDD Basics 통합 실행 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    rdd1 = __import__("01_spark_context_rdd_basics")
    rdd2 = __import__("02_rdd_transformations_actions")

    rdd1.main()
    rdd2.main()
    print("🎉 Week 13 - Level 1 실습 완료!")

if __name__ == "__main__":
    main()
