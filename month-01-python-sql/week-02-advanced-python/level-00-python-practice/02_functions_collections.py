#!/usr/bin/env python3
"""Basic Python 02: functions and collections."""


def normalize_transaction(transaction: dict) -> dict:
    return {
        "tx_id": str(transaction["tx_id"]),
        "amount": float(transaction["amount"]),
        "currency": str(transaction.get("currency", "KRW")).upper(),
    }


def main() -> None:
    raw_transactions = [
        {"tx_id": 1, "amount": "1200.5", "currency": "krw"},
        {"tx_id": 2, "amount": 800},
    ]

    normalized = [normalize_transaction(item) for item in raw_transactions]
    by_id = {item["tx_id"]: item for item in normalized}

    print(f"변환된 거래: {normalized}")
    print(f"TX-1 조회 결과: {by_id.get('1')}")


if __name__ == "__main__":
    main()
