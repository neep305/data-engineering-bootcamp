#!/usr/bin/env python3
"""
Week 12 - Level 3: Freshness & Observability 통합 실행 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    freshness = __import__("01_freshness_checker")
    observability = __import__("02_elementary_observability")

    print("=" * 75)
    print("🚀 [Week 12 Level 3] Data Freshness & Schema Observability Runner")
    print("=" * 75)
    freshness.main()
    observability.main()
    print("\n🎉 Week 12 - Level 3 실습 완료!")

if __name__ == "__main__":
    main()
