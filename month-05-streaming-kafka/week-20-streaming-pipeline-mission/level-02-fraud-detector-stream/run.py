#!/usr/bin/env python3
"""
Week 20 - Level 2: Fraud Detector 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    f1 = __import__("01_realtime_fraud_anomaly_stream")
    f2 = __import__("02_streaming_sliding_window")

    f1.main()
    f2.main()
    print("🎉 Week 20 - Level 2 실습 완료!")

if __name__ == "__main__":
    main()
