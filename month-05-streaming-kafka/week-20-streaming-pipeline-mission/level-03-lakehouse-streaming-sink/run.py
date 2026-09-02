#!/usr/bin/env python3
"""
Week 20 - Level 3: Lakehouse Sink & Latency SLA 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    s1 = __import__("01_lakehouse_streaming_sink")
    s2 = __import__("02_latency_sla_monitor")

    s1.main()
    s2.main()
    print("🎉 Week 20 - Level 3 실습 완료!")

if __name__ == "__main__":
    main()
