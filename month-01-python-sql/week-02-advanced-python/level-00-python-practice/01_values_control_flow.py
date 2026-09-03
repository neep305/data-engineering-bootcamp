#!/usr/bin/env python3
"""Basic Python 01: values, conditions, and loops."""


def main() -> None:
    transactions = [
        {"tx_id": "TX-01", "amount": 12000, "status": "SUCCESS"},
        {"tx_id": "TX-02", "amount": 0, "status": "FAILED"},
        {"tx_id": "TX-03", "amount": 8500, "status": "SUCCESS"},
    ]

    total = 0
    successful_count = 0
    for transaction in transactions:
        if transaction["status"] == "SUCCESS":
            total += transaction["amount"]
            successful_count += 1

    print(f"성공 거래 수: {successful_count}")
    print(f"성공 거래 금액: {total:,}원")


if __name__ == "__main__":
    main()
