#!/usr/bin/env python3
"""
Week 19 - Level 3: Stream Joins & State Store 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    st1 = __import__("01_stream_stream_join")
    st2 = __import__("02_state_store_rocksdb_tuning")

    st1.main()
    st2.main()
    print("🎉 Week 19 - Level 3 실습 완료!")

if __name__ == "__main__":
    main()
