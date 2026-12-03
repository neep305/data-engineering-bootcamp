#!/usr/bin/env python3
"""
Week 09 - Level 3 - 실습 02: 최소 권한 IAM Role + STS AssumeRole 임시 자격증명 (실제 boto3)

실제로 수행하는 것:
  1. iam.create_policy        : 01_iam_least_privilege_policy.json 을 실제 IAM 정책으로 등록
  2. iam.create_role          : 신뢰 정책(trust policy)을 가진 Role 생성
  3. iam.attach_role_policy   : Role 에 최소 권한 정책 연결 (read back 으로 검증)
  4. sts.assume_role          : 실제 임시 자격증명(AccessKeyId/SecretAccessKey/SessionToken/Expiration) 발급
  5. 임시 자격증명으로 실제 S3 호출 (허용 경로 analytics/ 는 성공)
  6. 범위 밖 경로(secret/) 접근 시도 → 경계 검증

⚠️ LocalStack community edition 한계:
   IAM 정책의 런타임 강제(enforcement)는 LocalStack Pro 전용 기능이다(ENFORCE_IAM=1 은
   라이선스 필요). 따라서 community 에서는 범위 밖 S3 호출도 API 레벨에서 실제로 차단되지
   않는다. 이를 정직하게 출력하고, 정책 JSON 이 "정의하는" 최소 권한 경계는
   아래 evaluate_policy() 로컬 정책 평가 엔진(AWS 평가 규칙: 명시적 Deny > Allow > 묵시적 Deny)
   으로 실제로 증명한다. 이 정책 JSON 과 로직은 실제 AWS 로 그대로 이식 가능하다.
"""
import os
import sys
import json
import fnmatch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from aws_config import client, client_with_credentials  # noqa: E402

POLICY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "01_iam_least_privilege_policy.json")
BUCKET = "de-lakehouse-raw-2026"
POLICY_NAME = "Week9LeastPrivilegeAnalyticsPolicy"
ROLE_NAME = "Week9DataPipelineETLRole"


# --------------------------------------------------------------------------
# 로컬 IAM 정책 평가 엔진 (AWS 평가 규칙을 충실히 재현)
# --------------------------------------------------------------------------
def _as_list(v):
    return v if isinstance(v, list) else [v]


def _action_matches(patterns, action):
    return any(fnmatch.fnmatch(action, p) for p in _as_list(patterns))


def _resource_matches(patterns, resource):
    return any(fnmatch.fnmatch(resource, p) for p in _as_list(patterns))


def _condition_ok(condition, context):
    """StringLike / StringNotEquals 등 실습에 필요한 조건 연산자만 평가."""
    if not condition:
        return True
    for op, kv in condition.items():
        for key, expected in kv.items():
            actual = context.get(key)
            exp_list = _as_list(expected)
            if op == "StringLike":
                if actual is None or not any(fnmatch.fnmatch(actual, e) for e in exp_list):
                    return False
            elif op == "StringEquals":
                if actual not in exp_list:
                    return False
            elif op == "StringNotEquals":
                # 조건 키가 컨텍스트에 없으면 StringNotEquals 는 참으로 취급됨(요청에 헤더 없음)
                if actual is not None and actual in exp_list:
                    return False
    return True


def evaluate_policy(policy: dict, action: str, resource: str, context: dict = None):
    """반환: 'Allow' | 'ExplicitDeny' | 'ImplicitDeny' (AWS: 명시적 Deny > Allow > 묵시적 Deny)"""
    context = context or {}
    allowed = False
    for stmt in policy.get("Statement", []):
        if not _action_matches(stmt.get("Action", []), action):
            continue
        if not _resource_matches(stmt.get("Resource", []), resource):
            continue
        if not _condition_ok(stmt.get("Condition"), context):
            continue
        if stmt.get("Effect") == "Deny":
            return "ExplicitDeny"
        if stmt.get("Effect") == "Allow":
            allowed = True
    return "Allow" if allowed else "ImplicitDeny"


# --------------------------------------------------------------------------
def setup_iam(iam, policy_doc: dict) -> tuple:
    account = "000000000000"  # LocalStack 기본 계정
    policy_arn = f"arn:aws:iam::{account}:policy/{POLICY_NAME}"
    try:
        iam.create_policy(PolicyName=POLICY_NAME, PolicyDocument=json.dumps(policy_doc))
        print(f"📜 [IAM] 정책 생성: {policy_arn}")
    except iam.exceptions.EntityAlreadyExistsException:
        print(f"📜 [IAM] 정책 이미 존재: {policy_arn}")

    trust = {
        "Version": "2012-10-17",
        "Statement": [
            {"Effect": "Allow", "Principal": {"AWS": f"arn:aws:iam::{account}:root"},
             "Action": "sts:AssumeRole"}
        ],
    }
    try:
        role = iam.create_role(RoleName=ROLE_NAME, AssumeRolePolicyDocument=json.dumps(trust))
        role_arn = role["Role"]["Arn"]
        print(f"👤 [IAM] Role 생성: {role_arn}")
    except iam.exceptions.EntityAlreadyExistsException:
        role_arn = iam.get_role(RoleName=ROLE_NAME)["Role"]["Arn"]
        print(f"👤 [IAM] Role 이미 존재: {role_arn}")

    iam.attach_role_policy(RoleName=ROLE_NAME, PolicyArn=policy_arn)
    attached = iam.list_attached_role_policies(RoleName=ROLE_NAME)["AttachedPolicies"]
    print(f"🔗 [IAM] Role 에 연결된 정책(검증): {[p['PolicyName'] for p in attached]}")
    return role_arn, policy_arn


def main():
    print("=" * 75)
    print("🚀 [IAM Least-Privilege + STS AssumeRole] (LocalStack, 실제 boto3)")
    print("=" * 75)

    policy_doc = json.load(open(POLICY_FILE, encoding="utf-8"))
    iam = client("iam")
    sts = client("sts")
    s3_admin = client("s3")

    # 사전 준비: 버킷 확보
    if BUCKET not in [b["Name"] for b in s3_admin.list_buckets().get("Buckets", [])]:
        s3_admin.create_bucket(Bucket=BUCKET)

    # 1~3) 정책/Role 생성 및 연결
    role_arn, _ = setup_iam(iam, policy_doc)

    # 4) 실제 AssumeRole → 임시 자격증명
    resp = sts.assume_role(RoleArn=role_arn, RoleSessionName="AirflowDailyETLSession",
                           DurationSeconds=3600)
    creds = resp["Credentials"]
    print("\n✅ [STS] 임시 자격증명 발급 완료:")
    print(f"   🔑 AccessKeyId : {creds['AccessKeyId']}")
    print(f"   🎫 SessionToken: {creds['SessionToken'][:32]}... (길이 {len(creds['SessionToken'])})")
    print(f"   ⏳ Expiration  : {creds['Expiration']}")

    # 5) 임시 자격증명으로 실제 S3 호출 (허용 경로)
    s3_temp = client_with_credentials("s3", creds)
    allowed_key = "analytics/daily/report.parquet"
    s3_temp.put_object(Bucket=BUCKET, Key=allowed_key, Body=b"col1,col2\n1,2\n",
                       ServerSideEncryption="AES256")
    got = s3_temp.get_object(Bucket=BUCKET, Key=allowed_key)["Body"].read()
    print(f"\n🟢 [임시 자격증명] 허용 경로 s3://{BUCKET}/{allowed_key} 쓰기/읽기 성공 ({len(got)} bytes)")

    # 6) 범위 밖 경로 실제 시도
    denied_key = "secret/passwords.txt"
    try:
        s3_temp.put_object(Bucket=BUCKET, Key=denied_key, Body=b"topsecret",
                           ServerSideEncryption="AES256")
        print(f"🟠 [임시 자격증명] 범위 밖 경로 s3://{BUCKET}/{denied_key} 쓰기 → API 차단 안 됨")
        print("   ⚠️ LocalStack community 는 IAM enforcement 미지원(Pro 전용)이라 실제로 차단되지 않음.")
    except Exception as e:
        print(f"🔴 [임시 자격증명] 범위 밖 경로 접근 거부됨(AccessDenied): {e.__class__.__name__}")

    # 정책이 "정의하는" 최소 권한 경계 — 로컬 IAM 평가로 실제 증명
    print("\n🧪 [정책 평가 엔진] 정책 JSON 이 정의하는 실제 경계 (명시적 Deny > Allow > 묵시적 Deny):")
    cases = [
        ("s3:GetObject", f"arn:aws:s3:::{BUCKET}/analytics/x.parquet", {}, "Allow"),
        ("s3:PutObject", f"arn:aws:s3:::{BUCKET}/processed/y.parquet",
         {"s3:x-amz-server-side-encryption": "AES256"}, "Allow"),
        ("s3:GetObject", f"arn:aws:s3:::{BUCKET}/secret/z.txt", {}, "ImplicitDeny"),
        ("s3:PutObject", f"arn:aws:s3:::{BUCKET}/analytics/nocrypt.parquet",
         {}, "ExplicitDeny"),  # 암호화 헤더 없음 → DenyUnencryptedObjectUploads 발동
        ("s3:DeleteBucket", f"arn:aws:s3:::{BUCKET}", {}, "ImplicitDeny"),
    ]
    all_ok = True
    for action, resource, ctx, expected in cases:
        decision = evaluate_policy(policy_doc, action, resource, ctx)
        ok = decision == expected
        all_ok = all_ok and ok
        mark = "✅" if ok else "❌"
        print(f"   {mark} {action:16s} {resource.split(':::')[-1]:40s} → {decision} (기대 {expected})")
    assert all_ok, "정책 평가 결과가 기대와 불일치!"
    print("\n✅ 정책이 정의한 최소 권한 경계가 로컬 평가로 모두 검증됨")
    print("🎉 Level 3 - 02 실습 완료!")


if __name__ == "__main__":
    main()
