#!/usr/bin/env python3
"""
Week 24 - Level 3: Capstone Integration & Benchmark 러너 (실제 PySpark)
"""
import os
import sys
from importlib import import_module


def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    e1 = import_module("01_capstone_e2e_engine")
    e2 = import_module("02_sla_performance_benchmark")

    e1.main()
    print()
    e2.main()
    print("🎉 Week 24 - Level 3 실습 완료!")


if __name__ == "__main__":
    main()
