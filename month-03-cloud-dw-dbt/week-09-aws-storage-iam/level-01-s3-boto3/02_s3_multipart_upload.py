#!/usr/bin/env python3
"""
Week 09 - Level 1 - 실습 02: 대용량 데이터 전송을 위한 S3 Multipart Upload (실제 boto3)

실제 create_multipart_upload / upload_part / complete_multipart_upload 를 호출한다.
  - 15MB 페이로드를 5MB 파트 3개로 분할 업로드 (S3 최소 파트 크기 5MB, 마지막 파트 예외)
  - 업로드 후 다시 다운로드하여 MD5 체크섬으로 무결성 검증
"""
import os
import sys
import hashlib

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from aws_config import client  # noqa: E402

BUCKET = "de-lakehouse-raw-2026"
KEY = "bulk/large_dataset.bin"
PART_SIZE = 5 * 1024 * 1024        # 5MB (S3 멀티파트 최소 파트 크기)
TOTAL_SIZE = 15 * 1024 * 1024 + 512 * 1024  # 15.5MB → 파트 4개 (마지막 파트만 5MB 미만 허용)


def ensure_bucket(s3, bucket: str):
    existing = [b["Name"] for b in s3.list_buckets().get("Buckets", [])]
    if bucket not in existing:
        s3.create_bucket(Bucket=bucket)


def multipart_upload(s3, bucket: str, key: str, payload: bytes):
    print("1️⃣ [Initiate] create_multipart_upload 호출 → UploadId 발급")
    resp = s3.create_multipart_upload(Bucket=bucket, Key=key)
    upload_id = resp["UploadId"]
    print(f"   UploadId: {upload_id}")

    parts = []
    offset = 0
    part_number = 1
    try:
        while offset < len(payload):
            chunk = payload[offset : offset + PART_SIZE]
            up = s3.upload_part(
                Bucket=bucket,
                Key=key,
                PartNumber=part_number,
                UploadId=upload_id,
                Body=chunk,
            )
            parts.append({"PartNumber": part_number, "ETag": up["ETag"]})
            print(f"   ⚡ [Part #{part_number}] {len(chunk)/1024/1024:.2f}MB 업로드 → ETag={up['ETag']}")
            offset += PART_SIZE
            part_number += 1

        print("2️⃣ [Complete] complete_multipart_upload → 파트 결합 및 무결성 검증")
        s3.complete_multipart_upload(
            Bucket=bucket, Key=key, UploadId=upload_id, MultipartUpload={"Parts": parts}
        )
    except Exception:
        # 실패 시 미완료 멀티파트를 정리해 스토리지 낭비 방지
        s3.abort_multipart_upload(Bucket=bucket, Key=key, UploadId=upload_id)
        raise
    return len(parts)


def main():
    print("=" * 75)
    print(f"🚀 [S3 Multipart Upload] {TOTAL_SIZE/1024/1024:.1f}MB 대용량 파일 분할 업로드 (LocalStack)")
    print("=" * 75)

    s3 = client("s3")
    ensure_bucket(s3, BUCKET)

    # 재현 가능한 의사난수 페이로드 생성 (메모리 상)
    payload = os.urandom(TOTAL_SIZE)
    src_md5 = hashlib.md5(payload).hexdigest()
    print(f"📦 원본 페이로드 {len(payload)/1024/1024:.1f}MB, MD5={src_md5}")

    num_parts = multipart_upload(s3, BUCKET, KEY, payload)
    print(f"✅ [SUCCESS] {num_parts}개 파트로 멀티파트 업로드 완료")

    # 다운로드 후 재조립 무결성 검증
    obj = s3.get_object(Bucket=BUCKET, Key=KEY)
    downloaded = obj["Body"].read()
    dst_md5 = hashlib.md5(downloaded).hexdigest()
    print(f"📖 [검증] 다운로드 {len(downloaded)/1024/1024:.1f}MB, MD5={dst_md5}")

    assert src_md5 == dst_md5, "체크섬 불일치 — 데이터 손상!"
    print("🔒 [무결성 검증 통과] 원본 MD5 == 재조립 MD5")
    print("\n🎉 Level 1 - 02 실습 완료!")


if __name__ == "__main__":
    main()
