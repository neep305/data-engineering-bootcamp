#!/usr/bin/env python3
"""
Week 09 - Level 2 - 실습 02: S3 서버 측 암호화 SSE-S3(AES256) vs SSE-KMS (실제 boto3)

  - SSE-S3  : ServerSideEncryption="AES256" (AWS 관리형 키, 추가 비용 없음)
  - SSE-KMS : ServerSideEncryption="aws:kms" + KMS CMK (정밀 접근통제 + 감사)

실제 kms.create_key 로 CMK 를 만들고, 두 방식으로 put_object 한 뒤
head_object 응답 헤더(ServerSideEncryption / SSEKMSKeyId)가 실제로 다른지 검증한다.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from aws_config import client  # noqa: E402

BUCKET = "de-lakehouse-secure-2026"


def ensure_bucket(s3, bucket: str):
    existing = [b["Name"] for b in s3.list_buckets().get("Buckets", [])]
    if bucket not in existing:
        s3.create_bucket(Bucket=bucket)


def main():
    print("=" * 75)
    print("🚀 [S3 Encryption] 휴지 상태(Data-at-Rest) 암호화: SSE-S3 vs SSE-KMS (LocalStack)")
    print("=" * 75)

    s3 = client("s3")
    kms = client("kms")
    ensure_bucket(s3, BUCKET)

    # 0) KMS CMK 생성 (SSE-KMS 용)
    key = kms.create_key(Description="week09 de-lakehouse master key")
    key_id = key["KeyMetadata"]["KeyId"]
    print(f"🔑 [KMS] CMK 생성 완료: {key_id}")

    # 1) SSE-S3 (AES256)
    s3.put_object(
        Bucket=BUCKET, Key="sse-s3/report.json", Body=b'{"k":"v"}',
        ServerSideEncryption="AES256",
    )
    h1 = s3.head_object(Bucket=BUCKET, Key="sse-s3/report.json")
    sse1 = h1.get("ServerSideEncryption")
    print(f"🔒 [SSE-S3]  ServerSideEncryption={sse1!r}, SSEKMSKeyId={h1.get('SSEKMSKeyId')!r}")

    # 2) SSE-KMS (aws:kms)
    s3.put_object(
        Bucket=BUCKET, Key="sse-kms/report.json", Body=b'{"k":"v"}',
        ServerSideEncryption="aws:kms", SSEKMSKeyId=key_id,
    )
    h2 = s3.head_object(Bucket=BUCKET, Key="sse-kms/report.json")
    sse2 = h2.get("ServerSideEncryption")
    kms_id = h2.get("SSEKMSKeyId")
    print(f"🔐 [SSE-KMS] ServerSideEncryption={sse2!r}, SSEKMSKeyId={kms_id!r}")

    # 3) 실제 응답 헤더가 다른지 검증
    assert sse1 == "AES256", f"SSE-S3 헤더 예상과 다름: {sse1}"
    assert sse2 == "aws:kms", f"SSE-KMS 헤더 예상과 다름: {sse2}"
    assert kms_id and key_id in kms_id, "SSE-KMS 응답에 KMS Key ID 가 없음"
    print("\n✅ 두 방식의 암호화 응답 헤더가 실제로 다름을 확인 (AES256 vs aws:kms)")
    print("💡 SSE-KMS 는 KMS Key 정책으로 복호화 권한을 별도 통제 → IAM 권한이 있어도")
    print("   KMS decrypt 권한이 없으면 데이터를 열람할 수 없다.")

    print("\n🎉 Level 2 - 02 실습 완료!")


if __name__ == "__main__":
    main()
