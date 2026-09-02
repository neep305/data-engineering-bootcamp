#!/usr/bin/env python3
"""
Multi-stage 빌드 검증용 ETL 라이브러리 로딩 및 실행 테스트
"""
import sys
import psycopg2
import requests
import pydantic

def main():
    print("=" * 60)
    print("🚀 [Multi-Stage Container] 의존성 라이브러리 정상 로드 확인")
    print("=" * 60)
    print(f"📦 psycopg2 버전 : {psycopg2.__version__}")
    print(f"📦 requests 버전 : {requests.__version__}")
    print(f"📦 pydantic 버전 : {pydantic.__version__}")
    print(f"🐍 Python 경로  : {sys.executable}")
    print("=" * 60)
    print("✅ C 컴파일러(gcc, build-essential) 없이도 패키지가 완벽히 작동합니다!")

if __name__ == "__main__":
    main()
