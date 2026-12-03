#!/usr/bin/env python3
"""
Week 09 - Level 4 - 실습 03: Week 09 전체 실습 자동화 마스터 검증 러너

모든 레벨의 스크립트를 순차 실행하여 실제 boto3 + LocalStack 동작을 일괄 검증한다.
사전 준비:
  - Docker 로 LocalStack 실행 (상위 README '실습 환경 준비' 참고)
  - pip install -r requirements.txt
"""
import subprocess
import sys
import os


def run_task(path, title):
    print("\n" + "=" * 75)
    print(f"🚀 [실행 검증] {title}")
    print("=" * 75)
    result = subprocess.run([sys.executable, path], capture_output=True, text=True)
    print(result.stdout[-2000:])
    if result.returncode != 0:
        print(f"⚠️ Stderr:\n{result.stderr[-1500:]}")
    return result.returncode == 0


def main():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    tasks = [
        ("level-01-s3-boto3/01_s3_boto3_basics.py", "Level 1-01: S3 Boto3 Basics + Paginator"),
        ("level-01-s3-boto3/02_s3_multipart_upload.py", "Level 1-02: S3 Multipart Upload + 체크섬 검증"),
        ("level-02-lifecycle-security/01_s3_lifecycle_rules.py", "Level 2-01: S3 Lifecycle 규칙 적용/검증"),
        ("level-02-lifecycle-security/02_s3_encryption_kms.py", "Level 2-02: SSE-S3 vs SSE-KMS 암호화"),
        ("level-02-lifecycle-security/03_lifecycle_simulator.py", "Level 2-03: 비용 절감 추정 계산기"),
        ("level-03-iam-least-privilege/02_assume_role_auth.py", "Level 3-02: IAM 최소권한 + STS AssumeRole"),
        ("level-03-iam-least-privilege/03_policy_validator.py", "Level 3-03: IAM 정책 정적 감사기"),
        ("level-04-event-notifications/02_event_processor_lambda.py", "Level 4-02: S3 → SQS 이벤트 파이프라인"),
    ]

    success = 0
    for rel_path, title in tasks:
        full_path = os.path.join(base_dir, rel_path)
        if run_task(full_path, title):
            success += 1

    print("\n" + "=" * 75)
    print(f"🏁 Week 09 AWS Storage & IAM 전체 실습 검증 완료: {success}/{len(tasks)} 성공")
    print("=" * 75)
    sys.exit(0 if success == len(tasks) else 1)


if __name__ == "__main__":
    main()
