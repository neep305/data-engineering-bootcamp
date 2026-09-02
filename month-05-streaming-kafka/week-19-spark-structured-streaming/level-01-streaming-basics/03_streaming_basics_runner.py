#!/usr/bin/env python3
"""
Week 19 - Level 1: Streaming Basics 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    s1 = __import__("01_streaming_read_stream")
    s2 = __import__("02_output_modes_append_complete")

    s1.main()
    s2.main()
    print("🎉 Week 19 - Level 1 실습 완료!")

if __name__ == "__main__":
    main()
