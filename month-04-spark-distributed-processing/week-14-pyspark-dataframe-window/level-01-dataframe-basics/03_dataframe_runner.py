#!/usr/bin/env python3
"""
Week 14 - Level 1: PySpark DataFrame Basics 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    df1 = __import__("01_spark_session_schema")
    df2 = __import__("02_dataframe_transformations")

    df1.main()
    df2.main()
    print("🎉 Week 14 - Level 1 실습 완료!")

if __name__ == "__main__":
    main()
