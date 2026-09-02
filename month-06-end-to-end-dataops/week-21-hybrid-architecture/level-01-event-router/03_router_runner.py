#!/usr/bin/env python3
"""
Week 21 - Level 1: Event Router 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    r = __import__("02_hybrid_event_router")
    r.main()
    print("🎉 Week 21 - Level 1 실습 완료!")

if __name__ == "__main__":
    main()
