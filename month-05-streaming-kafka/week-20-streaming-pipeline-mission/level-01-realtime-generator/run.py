#!/usr/bin/env python3
"""
Week 20 - Level 1: Realtime Generator 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    gen = __import__("01_clickstream_event_generator")
    chk = __import__("02_producer_health_checker")

    events = gen.generate_live_event_stream(5)
    chk.check_producer_health(events)
    print("\n🎉 Week 20 - Level 1 실습 완료!")

if __name__ == "__main__":
    main()
