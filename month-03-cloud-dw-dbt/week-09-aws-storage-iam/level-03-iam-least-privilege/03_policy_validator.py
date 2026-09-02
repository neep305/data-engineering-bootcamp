#!/usr/bin/env python3
"""
Week 09 - Level 3 - 실습 03: IAM Policy 보안 취약점(와일드카드 남용 등) 자동 감사기
"""
import json
import os

def audit_iam_policy(policy_file_path: str):
    print("=" * 75)
    print(f"🛡️ [IAM Security Linter] '{policy_file_path}' 보안 감사 실행")
    print("=" * 75)

    with open(policy_file_path, "r", encoding="utf-8") as f:
        policy = json.load(f)

    violations = []
    statements = policy.get("Statement", [])
    
    for idx, stmt in enumerate(statements, 1):
        action = stmt.get("Action", [])
        resource = stmt.get("Resource", [])
        effect = stmt.get("Effect", "")

        # 1. Action 와일드카드 검사
        if action == "*" or "s3:*" in action:
            if effect == "Allow":
                violations.append(f"Statement #{idx}: 과도한 권한 (Action='*') 허용 발견!")

        # 2. Resource 와일드카드 검사
        if resource == "*" or "arn:aws:s3:::*" in resource:
            if effect == "Allow":
                violations.append(f"Statement #{idx}: 전체 S3 리소스(Resource='*') 접근 허용 발견!")

    if violations:
        print("🚨 [보안 위반 발견]:")
        for v in violations:
            print(f"  ❌ {v}")
    else:
        print("✅ [합격] 최소 권한 원칙(Least Privilege)을 철저히 준수한 안전한 정책입니다!")

def main():
    policy_path = os.path.join(os.path.dirname(__file__), "01_iam_least_privilege_policy.json")
    audit_iam_policy(policy_path)
    print("\n🎉 Level 3 - 03 실습 완료!")

if __name__ == "__main__":
    main()
