#!/usr/bin/env python3
"""
Week 09 - Level 1 - 실습 01: Boto3를 활용한 S3 버킷 및 객체 기본 I/O 연산
"""
import os
import json

# boto3 fallback / mock for local standalone execution
try:
    import boto3
    HAS_BOTO3 = True
except ImportError:
    HAS_BOTO3 = False

class LocalS3MockClient:
    def __init__(self, root_dir: str = "/tmp/mock_s3_storage"):
        self.root_dir = root_dir
        os.makedirs(root_dir, exist_ok=True)

    def create_bucket(self, Bucket: str):
        bpath = os.path.join(self.root_dir, Bucket)
        os.makedirs(bpath, exist_ok=True)
        print(f"🪣 [S3 Mock] 버킷 생성 완료: s3://{Bucket}")

    def put_object(self, Bucket: str, Key: str, Body: bytes):
        kpath = os.path.join(self.root_dir, Bucket, Key)
        os.makedirs(os.path.dirname(kpath), exist_ok=True)
        with open(kpath, "wb") as f:
            f.write(Body)
        print(f"📤 [S3 Mock] 객체 업로드: s3://{Bucket}/{Key} ({len(Body)} bytes)")

    def get_object(self, Bucket: str, Key: str) -> dict:
        kpath = os.path.join(self.root_dir, Bucket, Key)
        with open(kpath, "rb") as f:
            data = f.read()
        return {"Body": data}

def main():
    print("=" * 70)
    print("🚀 [AWS S3 Basics] Boto3 버킷 생성 및 데이터 레이크 객체 업로드")
    print("=" * 70)

    s3 = LocalS3MockClient()
    bucket_name = "de-lakehouse-raw-2026"
    s3.create_bucket(Bucket=bucket_name)

    # 파티션 경로 구조(Hive Style)로 데이터 업로드
    sample_data = json.dumps({"event_id": "E101", "user_id": "U1", "amount": 49000}).encode("utf-8")
    object_key = "year=2026/month=08/day=30/events_batch_01.json"
    
    s3.put_object(Bucket=bucket_name, Key=object_key, Body=sample_data)
    
    # 다운로드 검증
    resp = s3.get_object(Bucket=bucket_name, Key=object_key)
    print(f"📖 [S3 Mock] 객체 다운로드 검증: {resp['Body'].decode('utf-8')}")

    print("\n🎉 Level 1 - 01 실습 완료!")

if __name__ == "__main__":
    main()
