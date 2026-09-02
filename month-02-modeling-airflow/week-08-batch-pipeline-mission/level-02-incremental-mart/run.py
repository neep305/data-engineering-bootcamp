#!/usr/bin/env python3
"""
Week 08 - Level 2: 차원 및 팩트 증분 적재 통합 실행 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    scd_loader = __import__("01_dim_customer_scd2_loader")
    fact_loader = __import__("02_fact_sales_incremental_loader")

    print("=" * 75)
    print("🚀 [Week 08 Level 2] 차원 & 팩트 증분 마트 파이프라인 통합 실행")
    print("=" * 75)
    scd_loader.main()
    fact_loader.main()
    print("\n🎉 Week 08 - Level 2 실습 완료!")

if __name__ == "__main__":
    main()
