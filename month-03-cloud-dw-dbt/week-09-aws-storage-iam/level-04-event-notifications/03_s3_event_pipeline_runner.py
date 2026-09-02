#!/usr/bin/env python3
"""
Week 09 - Level 4 - 실습 03: AWS Storage & IAM Security 전체 실습 자동화 마스터 러너
"""
import subprocess
import sys
import os

def run_task(path, title):
    print("\n" + "=" * 75)
    print(f"🚀 [실행 검증] {title}")
    print("=" * 75)
    result = subprocess.run([sys.executable, path], capture_output=True, text=True)
    print(result.stdout)
    if result.stderr:
        print(f"⚠️ Stderr: {result.stderr}")
    return result.returncode == 0

def main():
    base_dir = os.path.dirname(os.path.dirname(__file__))
    tasks = [
        ("level-01-s3-boto3/01_s3_boto3_basics.py", "Level 1-01: S3 Boto3 Basics"),
        ("level-01-s3-boto3/02_s3_multipart_upload.py", "Level 1-02: S3 Multipart Upload"),
        ("level-02-lifecycle-security/01_s3_lifecycle_rules.py", "Level 2-01: S3 Lifecycle Rules"),
        ("level-02-lifecycle-security/02_s3_encryption_kms.py", "Level 2-02: S3 KMS Encryption"),
        ("level-02-lifecycle-security/03_lifecycle_simulator.py", "Level 2-03: Storage Cost Simulator"),
        ("level-03-iam-least-privilege/02_assume_role_auth.py", "Level 3-02: STS AssumeRole Auth"),
        ("level-03-iam-least-privilege/03_policy_validator.py", "Level 3-03: IAM Policy Linter"),
        ("level-04-event-notifications/02_event_processor_lambda.py", "Level 4-02: S3 Event Lambda Processor")
    ]

    success = 0
    for rel_path, title in tasks:
        full_path = os.path.join(base_dir, rel_path)
        if run_task(full_path, title):
            success += 1

    print("\n" + "=" * 75)
    print(f"🏁 Week 09 AWS Storage & IAM 전체 실습 검증 완료: {success}/{len(tasks)} 성공")
    print("=" * 75)

if __name__ == "__main__":
    main()
