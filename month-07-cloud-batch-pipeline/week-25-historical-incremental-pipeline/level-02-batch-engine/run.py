#!/usr/bin/env python3
"""
Week 25 - Level 2: Batch Engine (Historical Bulk & Incremental Upsert) 통합 실행 러너
"""
import os
import sys
import importlib

sys.path.insert(0, os.path.dirname(__file__))

def main():
    print("=" * 70)
    print("🚀 [Week 25 - Level 2] Historical & Incremental Batch Engines Runner")
    print("=" * 70)
    
    mod1 = importlib.import_module("01_historical_bulk_loader")
    mod1.main()
    print()
    mod2 = importlib.import_module("02_incremental_upsert_loader")
    mod2.main()
    print()
    print("🌟 Level 2 전체 검증 완료 (Historical Bulk & Incremental Upsert Engines)!")

if __name__ == "__main__":
    main()
