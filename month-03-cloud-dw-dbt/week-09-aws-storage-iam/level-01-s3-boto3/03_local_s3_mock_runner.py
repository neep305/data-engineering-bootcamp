#!/usr/bin/env python3
"""
Week 09 - Level 1: S3 Boto3 기초 실습 통합 실행 러너

01_s3_boto3_basics.py 와 02_s3_multipart_upload.py 를 순차 실행한다.
두 스크립트 모두 실제 boto3 API 로 LocalStack(localhost:4566)에 접속한다.
사전 준비: docker 로 LocalStack 실행 + `pip install -r requirements.txt` (상위 README 참고)
"""
import os
import sys

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, script_dir)

    boto3_basics = __import__("01_s3_boto3_basics")
    multipart = __import__("02_s3_multipart_upload")

    boto3_basics.main()
    multipart.main()
    print("\n🎉 Week 09 - Level 1 S3 I/O 실습 완료!")

if __name__ == "__main__":
    main()
