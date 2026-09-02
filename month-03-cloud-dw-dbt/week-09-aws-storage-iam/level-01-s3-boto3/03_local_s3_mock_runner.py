#!/usr/bin/env python3
"""
Week 09 - Level 1: S3 Boto3 기초 실습 통합 실행 러너
"""
import os
import sys

def main():
    script_dir = os.path.dirname(__file__)
    sys.path.append(script_dir)

    boto3_basics = __import__("01_s3_boto3_basics")
    multipart = __import__("02_s3_multipart_upload")

    boto3_basics.main()
    multipart.main()
    print("🎉 Week 09 - Level 1 S3 I/O 실습 완료!")

if __name__ == "__main__":
    main()
