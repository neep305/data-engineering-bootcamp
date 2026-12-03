#!/usr/bin/env python3
"""
Week 09 - Level 4 - 실습 02: S3 이벤트 알림 → SQS 실시간 파이프라인 트리거 (실제 boto3)

실제로 수행하는 것:
  1. sqs.create_queue                        : 이벤트 수신용 큐 생성
  2. sqs.set_queue_attributes                : S3 가 큐로 메시지를 보낼 수 있도록 큐 정책 부여
  3. s3.put_bucket_notification_configuration: ObjectCreated:* / ObjectRemoved:* → SQS 연결
  4. s3.put_object / delete_object           : .parquet 업로드·삭제로 실제 이벤트 발생
  5. sqs.receive_message                     : 큐를 실제 폴링하여 수신된 이벤트 JSON 출력
  6. process_s3_event()                      : 수신 이벤트를 처리 (README 과제 #4: ObjectRemoved:Delete 시 메타스토어 동기화 로그)

SQS 를 1차 데모로 사용한다(LocalStack community 에서 Lambda 이벤트 소스 매핑보다 안정적).
process_s3_event() 는 Lambda 핸들러로도 그대로 재사용 가능한 순수 함수다.
"""
import os
import sys
import json
import time
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from aws_config import client  # noqa: E402

BUCKET = "de-lakehouse-raw-2026"
QUEUE_NAME = "de-lakehouse-ingest-events"
PREFIX = "raw_events/"
SUFFIX = ".parquet"


def process_s3_event(event: dict) -> dict:
    """S3 이벤트 레코드를 처리. Lambda 핸들러로도 재사용 가능한 순수 함수."""
    processed = []
    for r in event.get("Records", []):
        name = r.get("eventName", "")
        s3i = r.get("s3", {})
        bucket = s3i.get("bucket", {}).get("name")
        key = urllib.parse.unquote_plus(s3i.get("object", {}).get("key", ""))
        size = s3i.get("object", {}).get("size", 0)

        if name.startswith("ObjectCreated"):
            print(f"   📥 [신규 파일] s3://{bucket}/{key} ({size} bytes) → Airflow/ECS ETL 트리거")
            processed.append({"event": name, "key": key, "action": "TRIGGER_ETL"})
        elif name.startswith("ObjectRemoved"):
            # README 과제 #4: 삭제 이벤트 시 메타스토어 동기화 로그
            print(f"   🗑️ [삭제 감지] s3://{bucket}/{key} → Glue/Hive 메타스토어 파티션 동기화 로그 기록")
            processed.append({"event": name, "key": key, "action": "SYNC_METASTORE_DELETE"})
        else:
            processed.append({"event": name, "key": key, "action": "IGNORED"})
    return {"statusCode": 200, "processed": processed}


def setup_queue(sqs, account="000000000000", region="us-east-1"):
    q = sqs.create_queue(QueueName=QUEUE_NAME)
    queue_url = q["QueueUrl"]
    queue_arn = sqs.get_queue_attributes(QueueUrl=queue_url, AttributeNames=["QueueArn"])[
        "Attributes"
    ]["QueueArn"]
    # S3 가 이 큐로 메시지를 보낼 수 있도록 하는 큐 정책 (실제 AWS 에서 필수)
    policy = {
        "Version": "2012-10-17",
        "Statement": [
            {
                "Effect": "Allow",
                "Principal": {"Service": "s3.amazonaws.com"},
                "Action": "sqs:SendMessage",
                "Resource": queue_arn,
                "Condition": {"ArnLike": {"aws:SourceArn": f"arn:aws:s3:::{BUCKET}"}},
            }
        ],
    }
    sqs.set_queue_attributes(QueueUrl=queue_url, Attributes={"Policy": json.dumps(policy)})
    return queue_url, queue_arn


def poll_events(sqs, queue_url, max_wait=15):
    """큐를 실제 폴링. S3 테스트 이벤트(s3:TestEvent)는 건너뛰고 실제 레코드만 수집."""
    collected = []
    deadline = time.time() + max_wait
    while time.time() < deadline:
        resp = sqs.receive_message(
            QueueUrl=queue_url, MaxNumberOfMessages=10, WaitTimeSeconds=2
        )
        for msg in resp.get("Messages", []):
            body = json.loads(msg["Body"])
            sqs.delete_message(QueueUrl=queue_url, ReceiptHandle=msg["ReceiptHandle"])
            if body.get("Event") == "s3:TestEvent":
                continue
            if "Records" in body:
                collected.append(body)
        if collected:
            break
    return collected


def main():
    print("=" * 75)
    print("🚀 [S3 → SQS 이벤트 파이프라인] 신규 파일 유입 실시간 감지 (LocalStack, 실제 boto3)")
    print("=" * 75)

    s3 = client("s3")
    sqs = client("sqs")

    if BUCKET not in [b["Name"] for b in s3.list_buckets().get("Buckets", [])]:
        s3.create_bucket(Bucket=BUCKET)

    # 1~2) 큐 생성 및 정책
    queue_url, queue_arn = setup_queue(sqs)
    print(f"📮 [SQS] 큐 준비 완료: {queue_arn}")

    # 3) S3 → SQS 이벤트 알림 구성 (prefix/suffix 필터 포함)
    notif = {
        "QueueConfigurations": [
            {
                "Id": "IngestParquetToSQS",
                "QueueArn": queue_arn,
                "Events": ["s3:ObjectCreated:*", "s3:ObjectRemoved:*"],
                "Filter": {
                    "Key": {
                        "FilterRules": [
                            {"Name": "prefix", "Value": PREFIX},
                            {"Name": "suffix", "Value": SUFFIX},
                        ]
                    }
                },
            }
        ]
    }
    s3.put_bucket_notification_configuration(
        Bucket=BUCKET, NotificationConfiguration=notif
    )
    # 구성 검증(read back)
    rb = s3.get_bucket_notification_configuration(Bucket=BUCKET)
    print(f"🔔 [S3] 알림 구성 적용/검증: {len(rb.get('QueueConfigurations', []))}개 QueueConfiguration")

    # 4) 실제 이벤트 발생: parquet 업로드 + 삭제
    key = f"{PREFIX}year=2026/month=09/part-001{SUFFIX}"
    s3.put_object(Bucket=BUCKET, Key=key, Body=os.urandom(2048))
    print(f"📤 [S3] 객체 업로드로 ObjectCreated 이벤트 발생: {key}")

    # 5) SQS 실제 폴링 → 수신 이벤트 JSON 출력
    print("\n⏳ [SQS] 큐 폴링 중...")
    events = poll_events(sqs, queue_url)
    assert events, "SQS 에서 S3 이벤트를 수신하지 못함!"
    print(f"✅ [SQS] {len(events)}개 이벤트 메시지 수신. 첫 레코드 요약:")
    first_rec = events[0]["Records"][0]
    print(json.dumps({
        "eventName": first_rec.get("eventName"),
        "bucket": first_rec["s3"]["bucket"]["name"],
        "key": first_rec["s3"]["object"]["key"],
        "size": first_rec["s3"]["object"].get("size"),
    }, indent=2))

    # 6) 이벤트 처리
    print("\n⚙️ [처리] 수신 이벤트를 process_s3_event() 로 처리:")
    for ev in events:
        process_s3_event(ev)

    # (보너스) 삭제 이벤트도 실제로 검증 — README 과제 #4
    s3.delete_object(Bucket=BUCKET, Key=key)
    print(f"\n🗑️ [S3] 객체 삭제로 ObjectRemoved 이벤트 발생: {key}")
    del_events = poll_events(sqs, queue_url)
    if del_events:
        print(f"✅ [SQS] 삭제 이벤트 {len(del_events)}개 수신 → 메타스토어 동기화 처리:")
        for ev in del_events:
            process_s3_event(ev)
    else:
        print("⚠️ 삭제 이벤트 미수신 (일부 LocalStack 버전에서 ObjectRemoved 필터 지원 편차)")

    print("\n🎉 Level 4 - 02 실습 완료!")


if __name__ == "__main__":
    main()
