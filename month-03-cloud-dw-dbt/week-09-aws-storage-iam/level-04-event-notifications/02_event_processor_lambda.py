#!/usr/bin/env python3
"""
Week 09 - Level 4 - 실습 02: S3 ObjectCreated 이벤트 처리 Lambda 핸들러
"""
import json
import urllib.parse

def lambda_handler(event: dict, context: any = None) -> dict:
    print("=" * 75)
    print("🚀 [Lambda S3 Event Handler] 신규 S3 파일 유입 실시간 감지")
    print("=" * 75)

    processed_objects = []
    records = event.get("Records", [])

    for r in records:
        s3_info = r.get("s3", {})
        bucket = s3_info.get("bucket", {}).get("name")
        raw_key = s3_info.get("object", {}).get("key", "")
        key = urllib.parse.unquote_plus(raw_key)
        size_bytes = s3_info.get("object", {}).get("size", 0)

        print(f"📥 [신규 파일 도착] s3://{bucket}/{key} ({size_bytes} bytes)")
        print(f"  ⚡ Airflow / ECS 쪽에 ETL 파이프라인 트리거 신호 발송...")
        processed_objects.append({"bucket": bucket, "key": key, "status": "TRIGGERED"})

    return {
        "statusCode": 200,
        "body": json.dumps({"message": f"{len(processed_objects)}개 파일 파이프라인 트리거 완료", "results": processed_objects})
    }

def main():
    sample_s3_event = {
        "Records": [
            {
                "eventVersion": "2.1",
                "eventSource": "aws:s3",
                "eventName": "ObjectCreated:Put",
                "s3": {
                    "bucket": {"name": "de-lakehouse-raw-2026"},
                    "object": {"key": "raw_events/year=2026/month=08/part-001.parquet", "size": 1548290}
                }
            }
        ]
    }

    result = lambda_handler(sample_s3_event)
    print(f"\n📊 Lambda 처리 결과: {result['body']}")
    print("\n🎉 Level 4 - 02 실습 완료!")

if __name__ == "__main__":
    main()
