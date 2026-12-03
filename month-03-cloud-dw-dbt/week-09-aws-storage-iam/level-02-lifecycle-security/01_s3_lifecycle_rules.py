#!/usr/bin/env python3
"""
Week 09 - Level 2 - 실습 01: S3 수명 주기(Lifecycle Configuration) 규칙 적용 (실제 boto3)

실제 put_bucket_lifecycle_configuration 으로 규칙을 적용한 뒤,
get_bucket_lifecycle_configuration 으로 다시 읽어와 실제 반영되었는지 검증한다.

규칙:
  - raw_logs/ 접두사: 30일 후 STANDARD_IA → 90일 후 GLACIER → 365일 후 만료
  - 미완료 멀티파트 업로드는 7일 후 자동 중단 (README Level 2 과제)
  - 구버전 객체는 14일 후 영구 삭제
"""
import os
import sys
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from aws_config import client  # noqa: E402

BUCKET = "de-lakehouse-raw-2026"


def get_data_lake_lifecycle_policy() -> dict:
    return {
        "Rules": [
            {
                "ID": "DataLakeTieringAndRetentionPolicy",
                "Status": "Enabled",
                "Filter": {"Prefix": "raw_logs/"},
                "Transitions": [
                    {"Days": 30, "StorageClass": "STANDARD_IA"},   # 드물게 접근하는 계층
                    {"Days": 90, "StorageClass": "GLACIER"},        # 아카이브 계층
                ],
                "Expiration": {"Days": 365},                        # 1년 후 만료 삭제
                # README Level 2 과제: 미완료 멀티파트 7일 후 자동 중단
                "AbortIncompleteMultipartUpload": {"DaysAfterInitiation": 7},
                # 버전 관리 버킷의 구버전 객체 정리
                "NoncurrentVersionExpiration": {"NoncurrentDays": 14},
            }
        ]
    }


def ensure_bucket(s3, bucket: str):
    existing = [b["Name"] for b in s3.list_buckets().get("Buckets", [])]
    if bucket not in existing:
        s3.create_bucket(Bucket=bucket)


def main():
    print("=" * 75)
    print("🚀 [S3 Lifecycle Policy] 스토리지 계층화 규칙 적용 및 검증 (LocalStack)")
    print("=" * 75)

    s3 = client("s3")
    ensure_bucket(s3, BUCKET)

    policy = get_data_lake_lifecycle_policy()
    print("📋 적용할 정책:")
    print(json.dumps(policy, indent=2))

    # 1) 실제 적용
    s3.put_bucket_lifecycle_configuration(
        Bucket=BUCKET, LifecycleConfiguration=policy
    )
    print("\n✅ put_bucket_lifecycle_configuration 적용 완료")

    # 2) 다시 읽어와 검증
    resp = s3.get_bucket_lifecycle_configuration(Bucket=BUCKET)
    rules = resp["Rules"]
    print(f"🔎 [검증] get_bucket_lifecycle_configuration → {len(rules)}개 규칙 조회됨")

    rule = rules[0]
    transitions = {t["StorageClass"]: t["Days"] for t in rule.get("Transitions", [])}
    print(f"   전환 규칙: {transitions}")
    print(f"   만료: {rule.get('Expiration')}")
    print(f"   미완료 멀티파트 중단: {rule.get('AbortIncompleteMultipartUpload')}")

    assert transitions.get("STANDARD_IA") == 30
    assert transitions.get("GLACIER") == 90
    assert rule["AbortIncompleteMultipartUpload"]["DaysAfterInitiation"] == 7
    print("✅ 적용한 규칙과 조회 결과 일치 확인")

    print("\n🎉 Level 2 - 01 실습 완료!")


if __name__ == "__main__":
    main()
