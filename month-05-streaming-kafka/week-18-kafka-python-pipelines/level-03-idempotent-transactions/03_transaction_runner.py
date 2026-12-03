#!/usr/bin/env python3
"""
Week 18 - Level 3: Idempotence & Transactions 통합 러너 (실습 01 + 02 실제 브로커 실행)
"""
import os
import sys


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, script_dir)

    t1 = __import__("01_idempotent_producer_internals")
    t2 = __import__("02_transactional_produce_consume")

    t1.main()
    t2.main()

    print("\n" + "=" * 75)
    print("🎉 Week 18 - Level 3 실습 완료! (멱등성 + Exactly-Once 트랜잭션)")
    print("=" * 75)


if __name__ == "__main__":
    main()
