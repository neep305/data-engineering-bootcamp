#!/usr/bin/env python3
"""
Level 1 - 실습 02: Pydantic 스키마 검증 및 데이터 제약조건 처리
"""
from typing import Optional, List
from datetime import datetime

try:
    from pydantic import BaseModel, Field, field_validator, ValidationError
except ImportError:
    # Pydantic이 설치되지 않은 환경을 위한 경량 Mock Fallback
    print("ℹ️ pydantic 라이브러리가 없어 내장 검증 클래스로 대체 실행합니다.")
    class BaseModel:
        def __init__(self, **kwargs):
            for k, v in kwargs.items():
                setattr(self, k, v)
        def model_dump(self):
            return self.__dict__
    class Field:
        def __init__(self, default=None, **kwargs): pass
    def field_validator(*args, **kwargs):
        def decorator(fn): return fn
        return decorator
    class ValidationError(Exception): pass

class UserRegistrationModel(BaseModel):
    user_id: str
    email: str
    age: int
    signup_channel: str
    created_at: str

    @classmethod
    def validate_and_create(cls, raw: dict) -> "UserRegistrationModel":
        # 유효성 검사 규칙
        email = raw.get("email", "")
        if "@" not in email or "." not in email:
            raise ValueError(f"유효하지 않은 이메일 형식: {email}")
        
        age = int(raw.get("age", 0))
        if age < 14 or age > 120:
            raise ValueError(f"가입 허용 연령(14~120세) 위반: {age}세")

        return cls(
            user_id=str(raw["user_id"]),
            email=email,
            age=age,
            signup_channel=str(raw.get("signup_channel", "WEB")).upper(),
            created_at=raw.get("created_at", datetime.now().isoformat())
        )

def main():
    print("=" * 65)
    print("🚀 [Schema Validation] 데이터 파이프라인 유효성 검증 실습")
    print("=" * 65)

    test_payloads = [
        {"user_id": "U101", "email": "valid.user@example.com", "age": 28, "signup_channel": "mobile_app"},
        {"user_id": "U102", "email": "invalid_email_at_domain", "age": 24, "signup_channel": "web"}, # 이메일 에러
        {"user_id": "U103", "email": "child@kids.com", "age": 10, "signup_channel": "web"},          # 연령 제한 에러
    ]

    for idx, item in enumerate(test_payloads, 1):
        print(f"\n🧪 [테스트 케이스 #{idx}] 데이터: {item}")
        try:
            user = UserRegistrationModel.validate_and_create(item)
            print(f"  ✅ 검증 통과: ID={user.user_id}, Email={user.email}, Age={user.age}세, Channel={user.signup_channel}")
        except ValueError as err:
            print(f"  ❌ 검증 실패 (적재 제외): {err}")

    print("\n🎉 Level 1 - 02 실습 완료!")

if __name__ == "__main__":
    main()
