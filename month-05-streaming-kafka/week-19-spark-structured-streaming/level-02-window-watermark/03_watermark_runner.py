#!/usr/bin/env python3
"""
Week 19 - Level 2: Window & Watermark 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    w1 = __import__("01_tumbling_window_event_time")
    w2 = __import__("02_watermark_late_data_drop")

    w1.main()
    w2.main()
    print("🎉 Week 19 - Level 2 실습 완료!")

if __name__ == "__main__":
    main()
