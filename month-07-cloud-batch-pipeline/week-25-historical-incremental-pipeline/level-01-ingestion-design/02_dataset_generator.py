#!/usr/bin/env python3
"""
Week 25 - Level 1 - 실습 02: Historical 및 Incremental 모의 데이터셋 생성기 (Mock Cloud S3 Dataset Generator)
"""
import json
import os
import random
from datetime import datetime, timedelta
from typing import List, Dict, Any

class MockCloudDatasetGenerator:
    """
    S3/Data Lake에 업로드될 Historical 및 Incremental 시나리오용 JSONL 데이터를 생성합니다.
    """
    def __init__(self, base_output_dir: str = "/tmp/cloud_batch_data"):
        self.base_output_dir = base_output_dir
        os.makedirs(base_output_dir, exist_ok=True)

    def generate_historical_dataset(self, num_records: int = 1000) -> str:
        """과거 베이스라인 데이터셋 생성 (2025년 기준)"""
        output_path = os.path.join(self.base_output_dir, "historical_2025.jsonl")
        start_date = datetime(2025, 1, 1)
        
        with open(output_path, "w", encoding="utf-8") as f:
            for i in range(1, num_records + 1):
                days_offset = (i * 364) // num_records
                dt = start_date + timedelta(days=days_offset, minutes=(i % 1440))
                record = {
                    "txn_id": f"TXN-HIST-{i:06d}",
                    "user_id": f"USER-{(i % 150) + 1:04d}",
                    "amount": random.randint(10, 500) * 1000,
                    "currency": random.choice(["KRW", "USD", "EUR"]),
                    "status": "COMPLETED",
                    "txn_timestamp": dt.strftime("%Y-%m-%d %H:%M:%S"),
                    "updated_at": dt.strftime("%Y-%m-%d %H:%M:%S")
                }
                f.write(json.dumps(record) + "\n")
        return output_path

    def generate_incremental_day1_dataset(self, num_records: int = 200) -> str:
        """Day 1 정상 증분 데이터 생성 (신규 인서트 + 일부 기존 Historical 건에 대한 환불/취소 업데이트)"""
        output_path = os.path.join(self.base_output_dir, "incremental_2026_01_01.jsonl")
        dt_base = datetime(2026, 1, 1, 9, 0, 0)
        
        with open(output_path, "w", encoding="utf-8") as f:
            # 1. 신규 Insert 건
            for i in range(1, num_records - 19):
                dt = dt_base + timedelta(minutes=i * 2)
                record = {
                    "txn_id": f"TXN-INC1-{i:06d}",
                    "user_id": f"USER-{(i % 100) + 1:04d}",
                    "amount": random.randint(15, 300) * 1000,
                    "currency": "KRW",
                    "status": "COMPLETED",
                    "txn_timestamp": dt.strftime("%Y-%m-%d %H:%M:%S"),
                    "updated_at": dt.strftime("%Y-%m-%d %H:%M:%S")
                }
                f.write(json.dumps(record) + "\n")
            
            # 2. Historical 건 중 상태 변경(Update / Merge 대상) 20건
            for i in range(1, 21):
                dt = dt_base + timedelta(hours=10, minutes=i)
                record = {
                    "txn_id": f"TXN-HIST-{i:06d}",  # 기존 Historical ID
                    "user_id": f"USER-{(i % 150) + 1:04d}",
                    "amount": 25000,
                    "currency": "KRW",
                    "status": "REFUNDED",           # 상태 업데이트
                    "txn_timestamp": "2025-01-01 12:00:00",
                    "updated_at": dt.strftime("%Y-%m-%d %H:%M:%S") # 최신 수정일
                }
                f.write(json.dumps(record) + "\n")

        return output_path

    def generate_late_arriving_dataset(self) -> str:
        """지연 도착(Late-Arriving) 데이터셋 생성 (과거 발생 이벤트가 뒤늦게 유입)"""
        output_path = os.path.join(self.base_output_dir, "late_arriving_2026_01_02.jsonl")
        late_dt = datetime(2025, 12, 30, 22, 15, 0)
        
        with open(output_path, "w", encoding="utf-8") as f:
            for i in range(1, 31):
                record = {
                    "txn_id": f"TXN-LATE-{i:04d}",
                    "user_id": f"USER-{i:04d}",
                    "amount": 77000,
                    "currency": "KRW",
                    "status": "COMPLETED",
                    "txn_timestamp": late_dt.strftime("%Y-%m-%d %H:%M:%S"), # 지연된 과거 시간
                    "updated_at": late_dt.strftime("%Y-%m-%d %H:%M:%S")
                }
                f.write(json.dumps(record) + "\n")
        return output_path

    def generate_corrupted_schema_drift_dataset(self) -> str:
        """스키마 계약 위반 및 오염 데이터셋 (DLQ 테스트용)"""
        output_path = os.path.join(self.base_output_dir, "corrupted_drift_dataset.jsonl")
        
        bad_records = [
            # 1. 필수 PK (txn_id) 누락
            {"user_id": "USER-9999", "amount": 50000, "currency": "KRW", "status": "COMPLETED", "txn_timestamp": "2026-01-03 10:00:00", "updated_at": "2026-01-03 10:00:00"},
            # 2. 음수 금액 (비즈니스 룰 위반)
            {"txn_id": "TXN-BAD-0001", "user_id": "USER-9998", "amount": -99000, "currency": "KRW", "status": "COMPLETED", "txn_timestamp": "2026-01-03 10:05:00", "updated_at": "2026-01-03 10:05:00"},
            # 3. 지원되지 않는 알 수 없는 통화 코드 (스키마 위반)
            {"txn_id": "TXN-BAD-0002", "user_id": "USER-9997", "amount": 100, "currency": "BITCOIN", "status": "COMPLETED", "txn_timestamp": "2026-01-03 10:10:00", "updated_at": "2026-01-03 10:10:00"},
        ]
        # 4. 정상 건 10개 포함 (정상건은 통과해야 함)
        for i in range(1, 11):
            bad_records.append({
                "txn_id": f"TXN-VALID-{i:04d}",
                "user_id": f"USER-{i:04d}",
                "amount": 30000,
                "currency": "KRW",
                "status": "COMPLETED",
                "txn_timestamp": "2026-01-03 10:20:00",
                "updated_at": "2026-01-03 10:20:00"
            })

        with open(output_path, "w", encoding="utf-8") as f:
            for rec in bad_records:
                f.write(json.dumps(rec) + "\n")

        return output_path

def main():
    print("=" * 70)
    print("🚀 [Level 1-02] Mock Cloud S3 Dataset Generator Test")
    print("=" * 70)
    gen = MockCloudDatasetGenerator("/tmp/cloud_batch_test_data")
    p1 = gen.generate_historical_dataset(500)
    p2 = gen.generate_incremental_day1_dataset(100)
    p3 = gen.generate_late_arriving_dataset()
    p4 = gen.generate_corrupted_schema_drift_dataset()

    print(f"✅ 1. Historical Dataset 생성: {p1}")
    print(f"✅ 2. Incremental Dataset 생성: {p2}")
    print(f"✅ 3. Late-Arriving Dataset 생성: {p3}")
    print(f"✅ 4. Corrupted/Schema Drift Dataset 생성: {p4}")
    print("🎉 Level 1-02 데이터셋 생성기 검증 완료!")

if __name__ == "__main__":
    main()
