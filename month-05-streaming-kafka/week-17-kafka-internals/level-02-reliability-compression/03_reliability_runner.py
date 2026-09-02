#!/usr/bin/env python3
"""
Week 17 - Level 2: Reliability & Compression 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    r1 = __import__("01_producer_reliability_config")
    r2 = __import__("02_compression_snappy_gzip")

    r1.main()
    r2.main()
    print("🎉 Week 17 - Level 2 실습 완료!")

if __name__ == "__main__":
    main()
