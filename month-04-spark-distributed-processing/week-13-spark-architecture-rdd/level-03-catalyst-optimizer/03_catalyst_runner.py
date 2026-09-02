#!/usr/bin/env python3
"""
Week 13 - Level 3: Catalyst Optimizer & Execution Plans 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    cat1 = __import__("01_catalyst_logical_plan")
    cat2 = __import__("02_explain_physical_plan")

    cat1.main()
    cat2.main()
    print("🎉 Week 13 - Level 3 실습 완료!")

if __name__ == "__main__":
    main()
