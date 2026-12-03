#!/usr/bin/env python3
"""
Week 09 - Level 1 - 실습 01: Boto3 를 활용한 S3 버킷 및 객체 기본 I/O 연산

실제 boto3 로 LocalStack(로컬 AWS 에뮬레이터)에 다음을 수행합니다.
  - create_bucket        : 버킷 생성
  - put_object           : Hive 파티션 경로로 객체 업로드
  - get_object           : 객체 다운로드 및 검증
  - list_objects_v2      : Paginator 를 이용한 접두사(prefix) 기반 페이징 목록 조회 (README Level 1 과제)
"""
import os
import sys
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from aws_config import client  # noqa: E402

BUCKET = "de-lakehouse-raw-2026"


def ensure_bucket(s3, bucket: str):
    existing = [b["Name"] for b in s3.list_buckets().get("Buckets", [])]
    if bucket not in existing:
        s3.create_bucket(Bucket=bucket)
        print(f"🪣 [S3] 버킷 생성 완료: s3://{bucket}")
    else:
        print(f"🪣 [S3] 버킷 이미 존재: s3://{bucket}")


def list_objects_by_prefix(s3, bucket: str, prefix: str):
    """
    [README Level 1 과제 구현]
    특정 접두사(prefix) 아래 모든 객체를 list_objects_v2 Paginator 로 페이징 조회한다.
    실제 S3 는 응답당 최대 1000개만 반환하므로 대규모 버킷에서는 Paginator 가 필수다.
    Paginator 는 NextContinuationToken 을 자동으로 이어받아 모든 페이지를 순회한다.

    ※ LocalStack community edition 은 작은 MaxKeys(PageSize)에서 ContinuationToken 처리에
      버그가 있어 2페이지가 빈 응답으로 오는 경우가 있다. 그래서 여기서는 PageSize 를 강제하지
      않는다(전체가 1페이지로 반환됨). 실제 AWS 에서는 PageSize 를 지정해도 정상 동작한다.
    """
    paginator = s3.get_paginator("list_objects_v2")
    pages = paginator.paginate(Bucket=bucket, Prefix=prefix)
    keys = []
    for page_num, page in enumerate(pages, 1):
        contents = page.get("Contents", [])
        print(f"  📄 [Page {page_num}] {len(contents)}개 객체 (KeyCount={page.get('KeyCount')})")
        for obj in contents:
            keys.append(obj["Key"])
    return keys


def main():
    print("=" * 70)
    print("🚀 [AWS S3 Basics] Boto3 버킷 생성 및 데이터 레이크 객체 I/O (LocalStack)")
    print("=" * 70)

    s3 = client("s3")
    ensure_bucket(s3, BUCKET)

    # 1) Hive 스타일 파티션 경로로 여러 객체 업로드
    keys_written = []
    for day in range(28, 31):
        for batch in range(1, 3):
            key = f"year=2026/month=08/day={day}/events_batch_{batch:02d}.json"
            body = json.dumps(
                {"event_id": f"E-{day}-{batch}", "user_id": "U1", "amount": 49000 + batch}
            ).encode("utf-8")
            s3.put_object(Bucket=BUCKET, Key=key, Body=body)
            keys_written.append(key)
    # 다른 연도 데이터도 하나 넣어 prefix 필터가 실제로 걸러내는지 확인
    s3.put_object(Bucket=BUCKET, Key="year=2025/month=12/day=31/legacy.json", Body=b"{}")
    print(f"📤 [S3] 총 {len(keys_written) + 1}개 객체 업로드 완료")

    # 2) 단건 다운로드 검증
    resp = s3.get_object(Bucket=BUCKET, Key=keys_written[0])
    downloaded = resp["Body"].read().decode("utf-8")
    print(f"📖 [S3] 객체 다운로드 검증 ({keys_written[0]}): {downloaded}")

    # 3) 접두사 기반 페이징 조회 (과제)
    print("\n🔎 [Paginator] 'year=2026/' 접두사 객체 페이징 조회:")
    keys_2026 = list_objects_by_prefix(s3, BUCKET, "year=2026/")
    print(f"✅ 'year=2026/' 하위 객체 {len(keys_2026)}개 조회 (2025년 데이터는 제외됨)")

    assert len(keys_2026) == len(keys_written), "prefix 필터 결과 불일치!"
    print("\n🎉 Level 1 - 01 실습 완료!")


if __name__ == "__main__":
    main()
