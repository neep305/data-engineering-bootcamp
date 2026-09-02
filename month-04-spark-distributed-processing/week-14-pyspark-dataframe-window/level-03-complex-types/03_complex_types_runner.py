#!/usr/bin/env python3
"""
Week 14 - Level 3: Complex Data Types & Explode 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    c1 = __import__("01_nested_json_struct_array")
    c2 = __import__("02_explode_flatten_analytics")

    c1.main()
    c2.main()
    print("🎉 Week 14 - Level 3 실습 완료!")

if __name__ == "__main__":
    main()
