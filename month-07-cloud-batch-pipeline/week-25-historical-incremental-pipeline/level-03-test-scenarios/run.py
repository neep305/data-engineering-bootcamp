#!/usr/bin/env python3
"""
Week 25 - Level 3: 6대 핵심 테스트 시나리오 & Data Quality Gate 통합 실행 러너
"""
import os
import sys
import importlib

sys.path.insert(0, os.path.dirname(__file__))

def main():
    print("=" * 80)
    print("🚀 [Week 25 - Level 3] 6 Core Test Scenarios & Quality Gate Runner")
    print("=" * 80)
    
    mod2 = importlib.import_module("02_data_quality_gate")
    mod2.main()
    print()
    mod1 = importlib.import_module("01_pipeline_test_suite")
    mod1.main()
    print()
    print("🌟 Level 3 전체 6대 테스트 시나리오 및 품질 게이트 검증 완료!")

if __name__ == "__main__":
    main()
