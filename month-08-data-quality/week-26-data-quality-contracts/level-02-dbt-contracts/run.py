#!/usr/bin/env python3
"""
Week 26 - Level 2: dbt 계약 & 테스트 러너 (REAL dbt CLI + DuckDB)
"""
import importlib
import os
import sys


def main():
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    importlib.import_module("01_dbt_contract_build").main()
    print()
    importlib.import_module("02_contract_failure_drills").main()
    print("\n🎉 Week 26 - Level 2 실습 완료!")


if __name__ == "__main__":
    main()
