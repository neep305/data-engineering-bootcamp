#!/usr/bin/env python3
"""
Week 12 - Level 1: Storage Ingestion 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    loader = __import__("01_s3_to_staging_loader")
    loader.main()
    print("🎉 Week 12 - Level 1 실습 완료!")

if __name__ == "__main__":
    main()
