#!/usr/bin/env python3
"""
Week 12 - Level 2: dbt Transformation 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    transform = __import__("01_dbt_core_mart_transform")
    transform.main()
    print("🎉 Week 12 - Level 2 실습 완료!")

if __name__ == "__main__":
    main()
