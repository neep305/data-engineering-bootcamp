#!/usr/bin/env python3
"""
Week 23 - Level 2: CI/CD 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    ci = __import__("02_ci_test_suite")
    ci.main()
    print("🎉 Week 23 - Level 2 실습 완료!")

if __name__ == "__main__":
    main()
