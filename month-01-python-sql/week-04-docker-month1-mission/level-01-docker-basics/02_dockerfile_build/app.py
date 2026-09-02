#!/usr/bin/env python3
"""
데이터 파싱 및 시스템 정보 출력 데모 스크립트
"""
import os
import sys
import json
from datetime import datetime

def main():
    print("=" * 60)
    print("🚀 [Containerized Python App] 데이터 파이프라인 전처리 작업 시작")
    print("=" * 60)
    
    # 환경변수 조회
    env_name = os.getenv("APP_ENV", "development")
    batch_date = os.getenv("BATCH_DATE", datetime.now().strftime("%Y-%m-%d"))
    
    print(f"📌 실행 환경 (APP_ENV)    : {env_name}")
    print(f"📌 배치 기준일 (BATCH_DATE): {batch_date}")
    print(f"📌 파이썬 버전           : {sys.version.split()[0]}")
    print(f"📌 현재 작업 디렉토리     : {os.getcwd()}")
    
    # 더미 데이터 파싱
    raw_payload = [
        {"event_id": 1001, "user_id": "u_881", "action": "view", "amount": 0},
        {"event_id": 1002, "user_id": "u_942", "action": "purchase", "amount": 49000},
        {"event_id": 1003, "user_id": "u_881", "action": "purchase", "amount": 120000},
    ]
    
    total_amount = sum(row["amount"] for row in raw_payload)
    purchase_count = sum(1 for row in raw_payload if row["action"] == "purchase")
    
    summary = {
        "batch_date": batch_date,
        "total_records": len(raw_payload),
        "purchase_count": purchase_count,
        "total_sales_amount": total_amount,
        "status": "SUCCESS"
    }
    
    print("\n📊 전처리 집계 결과 (JSON):")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    print("\n✅ 컨테이너 내부 데이터 처리 작업이 성공적으로 완료되었습니다.")

if __name__ == "__main__":
    main()
