#!/usr/bin/env python3
"""
Week 22 - Level 2: Schema Evolution & Time Travel 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    e1 = __import__("01_schema_evolution_add_column")
    e2 = __import__("02_time_travel_historical_query")

    e1.main()
    e2.main()
    print("🎉 Week 22 - Level 2 실습 완료!")

if __name__ == "__main__":
    main()
