#!/usr/bin/env python3
"""
Week 25 - Level 1: Ingestion Design & State Management 통합 실행 러너
"""
import os
import sys
import importlib

sys.path.insert(0, os.path.dirname(__file__))

def main():
    print("=" * 70)
    print("🚀 [Week 25 - Level 1] Ingestion Design & Watermark State Management Runner")
    print("=" * 70)
    
    mod1 = importlib.import_module("01_watermark_state_manager")
    mod1.main()
    print()
    mod2 = importlib.import_module("02_dataset_generator")
    mod2.main()
    print()
    print("🌟 Level 1 전체 검증 완료 (State Management & Dataset Generation)!")

if __name__ == "__main__":
    main()
