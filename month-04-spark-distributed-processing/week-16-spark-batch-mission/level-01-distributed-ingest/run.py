#!/usr/bin/env python3
"""
Week 16 - Level 1: Distributed Ingestion 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    ingest = __import__("01_distributed_raw_ingest")
    mapper = __import__("02_schema_mapper")

    ingest.main()
    mapper.main()
    print("🎉 Week 16 - Level 1 실습 완료!")

if __name__ == "__main__":
    main()
