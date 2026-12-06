#!/usr/bin/env python3
"""
Week 26 - Level 1: pandera 스키마 검증 러너
"""
import importlib
import os
import sys


def main():
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    importlib.import_module("01_pandera_schema_basics").main()
    print()
    importlib.import_module("02_contract_model_and_report").main()
    print("\n🎉 Week 26 - Level 1 실습 완료!")


if __name__ == "__main__":
    main()
