#!/usr/bin/env python3
"""
Week 23 - Level 3: Observability & Alerts 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    o1 = __import__("01_observability_metrics_collector")
    o2 = __import__("02_alert_router_pagerduty")

    o1.main()
    o2.main()
    print("🎉 Week 23 - Level 3 실습 완료!")

if __name__ == "__main__":
    main()
