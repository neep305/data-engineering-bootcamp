#!/usr/bin/env python3
"""
Level 1 - 실습 02: Pydantic 스키마 검증 및 데이터 제약조건 처리
"""
from datetime import datetime

from pydantic import BaseModel, Field, field_validator, ValidationError

class UserRegistrationModel(BaseModel):
    user_id: str
    email: str
    age: int = Field(ge=14, le=120)
    signup_channel: str = "WEB"
    created_at: datetime = Field(default_factory=datetime.now)

    @field_validator("email")
    @classmethod
    def validate_email(cls, email: str) -> str:
        if "@" not in email or "." not in email:
            raise ValueError(f"유효하지 않은 이메일 형식: {email}")
        return email

    @field_validator("signup_channel")
    @classmethod
    def normalize_signup_channel(cls, signup_channel: str) -> str:
        return signup_channel.upper()

def main():
    print("=" * 65)
    print("🚀 [Schema Validation] 데이터 파이프라인 유효성 검증 실습")
    print("=" * 65)

    test_payloads = [
        {"user_id": "U101", "email": "valid.user@example.com", "age": 28, "signup_channel": "mobile_app"},
        {"user_id": "U102", "email": "invalid_email_at_domain", "age": 24, "signup_channel": "web"}, # 이메일 에러
        {"user_id": "U103", "email": "child@kids.com", "age": "10", "signup_channel": "web"},          # 연령 제한 에러
    ]

    for idx, item in enumerate(test_payloads, 1):
        print(f"\n🧪 [테스트 케이스 #{idx}] 데이터: {item}")
        try:
            user = UserRegistrationModel(**item)
            print(f"  ✅ 검증 통과: ID={user.user_id}, Email={user.email}, Age={user.age}세, Channel={user.signup_channel}")
        except ValidationError as err:
            print(f"  ❌ 검증 실패 (적재 제외): {err}")

    print("\n🎉 Level 1 - 02 실습 완료!")

if __name__ == "__main__":
    main()
