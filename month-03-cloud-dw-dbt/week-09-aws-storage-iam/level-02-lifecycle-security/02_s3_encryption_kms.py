#!/usr/bin/env python3
"""
Week 09 - Level 2 - 실습 02: S3 서버 측 암호화 (SSE-S3 vs SSE-KMS) 보안 정책
"""
def demonstrate_s3_encryption():
    print("=" * 75)
    print("🚀 [S3 Security & Encryption] 휴지 상태 데이터(Data-at-Rest) 암호화")
    print("=" * 75)

    # 1. SSE-S3 (AES-256): AWS 관리형 키로 기본 암호화 (추가 비용 없음)
    sse_s3_headers = {
        "ServerSideEncryption": "AES256"
    }
    print(f"🔒 [1] 기본 암호화 (SSE-S3) Headers    : {sse_s3_headers}")

    # 2. SSE-KMS (AWS KMS): 고객 관리형 키(CMK)로 정밀 접근 통제 및 감사 로그 추적
    sse_kms_headers = {
        "ServerSideEncryption": "aws:kms",
        "SSEKMSKeyId": "arn:aws:kms:ap-northeast-2:123456789012:key/de-lakehouse-master-key"
    }
    print(f"🔐 [2] 금융/엔터프라이즈 암호화 (SSE-KMS): {sse_kms_headers}")
    print("💡 이점: KMS Key 정책을 통해 IAM 권한이 있어도 KMS 복호화 권한이 없으면 데이터를 열람할 수 없습니다.")

def main():
    demonstrate_s3_encryption()
    print("\n🎉 Level 2 - 02 실습 완료!")

if __name__ == "__main__":
    main()
