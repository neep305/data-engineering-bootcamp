#!/usr/bin/env python3
"""Basic Python 07: sorting, slicing, and list processing."""


TRANSACTIONS = [
    {"tx_id": "TX-01", "category": "BOOKS", "amount": 12000},
    {"tx_id": "TX-02", "category": "ELECTRONICS", "amount": 85000},
    {"tx_id": "TX-03", "category": "BOOKS", "amount": 18000},
    {"tx_id": "TX-04", "category": "GROCERY", "amount": 32000},
]


def main() -> None:
    by_amount = sorted(TRANSACTIONS, key=lambda item: item["amount"], reverse=True)
    print(f"금액 내림차순: {[item['tx_id'] for item in by_amount]}")

    amounts = [item["amount"] for item in by_amount]
    print(f"전체 금액: {amounts}")
    print(f"첫 두 건: {amounts[:2]}")
    print(f"마지막 건을 제외한 나머지: {amounts[:-1]}")
    print(f"마지막 한 건: {amounts[-1:]}")

    middle_transactions = TRANSACTIONS[1:3]
    print(f"두 번째부터 세 번째까지: {middle_transactions}")


if __name__ == "__main__":
    main()
