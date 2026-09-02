#!/usr/bin/env python3
"""
Week 22 - Level 3: Compaction & Z-Order 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    c1 = __import__("01_small_file_compaction")
    c2 = __import__("02_z_order_clustering")

    c1.main()
    c2.main()
    print("🎉 Week 22 - Level 3 실습 완료!")

if __name__ == "__main__":
    main()
