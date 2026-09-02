#!/usr/bin/env python3
"""
Week 09 - Level 3 - 실습 02: AWS STS AssumeRole 기반 임시 자격증명(Temporary Credentials) 발급
"""
import uuid
from datetime import datetime, timedelta

def simulate_sts_assume_role(role_arn: str, session_name: str, duration_seconds: int = 3600) -> dict:
    print("=" * 75)
    print(f"🚀 [AWS STS AssumeRole] 장기 키(Long-lived Key) 유출 방지 및 임시 인증")
    print(f"🎯 대상 Role ARN: {role_arn}")
    print("=" * 75)

    # 임시 세션 토큰 생성 시뮬레이션
    temp_credentials = {
        "AccessKeyId": f"ASIA{uuid.uuid4().hex[:16].upper()}",
        "SecretAccessKey": uuid.uuid4().hex + uuid.uuid4().hex[:8],
        "SessionToken": f"IQoJb3JpZ2luX2VjE...{uuid.uuid4().hex}...",
        "Expiration": (datetime.now() + timedelta(seconds=duration_seconds)).isoformat()
    }

    print("✅ 임시 자격증명 발급 완료:")
    print(f"  🔑 AccessKeyId     : {temp_credentials['AccessKeyId']}")
    print(f"  ⏳ Expiration(만료) : {temp_credentials['Expiration']} (1시간 유효)")
    print("\n💡 엔터프라이즈 보안: EC2 Instance Profile / EKS IRSA(IAM Roles for Service Accounts)를 활용하면")
    print("   코드 내에 Secret Key를 일절 저장하지 않고 안전하게 클라우드 리소스에 접근합니다.")
    return temp_credentials

def main():
    simulate_sts_assume_role(
        role_arn="arn:aws:iam::123456789012:role/DataPipelineETLExecutionRole",
        session_name="AirflowDailyETLSession"
    )
    print("\n🎉 Level 3 - 02 실습 완료!")

if __name__ == "__main__":
    main()
