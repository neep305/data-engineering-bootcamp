#!/usr/bin/env python3
"""
Week 24 - Level 3: Capstone Integration & Benchmark 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    e1 = __import__("01_capstone_e2e_engine")
    e2 = __import__("02_sla_performance_benchmark")

    e1.main()
    e2.main()
    print("🎉 Week 24 - Level 3 실습 완료!")

if __name__ == "__main__":
    main()
