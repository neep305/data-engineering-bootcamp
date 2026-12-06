#!/usr/bin/env python3
"""
Level 1 - 실습 01: Type Hinting과 Dataclass를 활용한 구조화된 데이터 모델링

[Week 02 Exercise 1 정답] payment_method 필드 추가 + 미인식 결제수단은 'CARD'로 기본 처리
"""
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Optional, Dict, Any, FrozenSet

# 허용 결제수단 화이트리스트 (그 외 값/누락은 CARD 로 정규화)
VALID_PAYMENT_METHODS: FrozenSet[str] = frozenset({"CARD", "BANK_TRANSFER", "KAKAO_PAY", "NAVER_PAY", "CASH"})
DEFAULT_PAYMENT_METHOD = "CARD"

@dataclass(frozen=True)
class UserTransaction:
    tx_id: str
    user_id: str
    amount: float
    currency: str
    transacted_at: datetime
    merchant_category: str
    # 기본값이 있는 필드 앞에 둬야 하므로 discount_code 보다 위에 선언
    payment_method: str = DEFAULT_PAYMENT_METHOD
    discount_code: Optional[str] = None

    @classmethod
    def from_raw_payload(cls, raw: Dict[str, Any]) -> "UserTransaction":
        """원시 데이터(딕셔너리)를 타입 안정성을 보장하며 객체로 파싱"""
        method = str(raw.get("payment_method") or DEFAULT_PAYMENT_METHOD).strip().upper()
        if method not in VALID_PAYMENT_METHODS:
            method = DEFAULT_PAYMENT_METHOD
        return cls(
            tx_id=str(raw["tx_id"]),
            user_id=str(raw["user_id"]),
            amount=float(raw["amount"]),
            currency=str(raw.get("currency", "KRW")).upper(),
            transacted_at=datetime.fromisoformat(raw["transacted_at"]),
            merchant_category=str(raw.get("merchant_category", "ETC")),
            payment_method=method,
            discount_code=raw.get("discount_code")
        )

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d["transacted_at"] = self.transacted_at.isoformat()
        return d

def main():
    print("=" * 65)
    print("🚀 [Type Hints & Dataclass] 트랜잭션 데이터 모델링 실습")
    print("=" * 65)

    raw_data = {
        "tx_id": "TX-90012",
        "user_id": "USR-401",
        "amount": "125000.5",  # 문자열 입력
        "currency": "krw",
        "transacted_at": "2026-08-30T15:30:00",
        "merchant_category": "ELECTRONICS",
        "discount_code": "SUMMER_SALE",
        "payment_method": "PAYPAL_UNKNOWN",  # 미인식 결제수단 -> CARD
    }

    tx = UserTransaction.from_raw_payload(raw_data)
    print(f"✅ 파싱 성공 객체: {tx}")
    print(f"📌 결제 금액: {tx.amount:,.1f} {tx.currency}")
    print(f"📌 결제 수단: {tx.payment_method}")
    print(f"📌 할인 코드 적용 여부: {tx.discount_code is not None}")
    print(f"📌 직렬화(Dict): {tx.to_dict()}")
    print("\n🎉 Level 1 - 01 실습 완료!")

if __name__ == "__main__":
    main()
