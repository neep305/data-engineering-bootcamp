#!/usr/bin/env python3
"""
Week 18 - Level 3: Idempotence & Transactions 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    t1 = __import__("01_idempotent_producer_internals")
    t2 = __import__("02_transactional_produce_consume")

    t1.main()
    t2.main()
    print("🎉 Week 18 - Level 3 실습 완료!")

if __name__ == "__main__":
    main()
