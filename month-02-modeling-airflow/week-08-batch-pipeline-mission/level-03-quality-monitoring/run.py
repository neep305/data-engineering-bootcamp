#!/usr/bin/env python3
"""
Week 08 - Level 3: 데이터 품질 및 모니터링 통합 실행 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    quality = __import__("01_null_and_range_checker")
    anomaly = __import__("02_anomaly_volume_detector")

    print("=" * 75)
    print("🚀 [Week 08 Level 3] Data Quality Gateways & Volume SLA Monitoring")
    print("=" * 75)
    quality.main()
    anomaly.main()
    print("\n🎉 Week 08 - Level 3 실습 완료!")

if __name__ == "__main__":
    main()
