#!/usr/bin/env python3
"""Basic Python 03: comprehensions and iterator basics."""


def successful_amounts(transactions: list[dict]) -> list[int]:
    return [
        transaction["amount"]
        for transaction in transactions
        if transaction["status"] == "SUCCESS"
    ]


def stream_amounts(transactions: list[dict]):
    for transaction in transactions:
        if transaction["status"] == "SUCCESS":
            yield transaction["amount"]


def main() -> None:
    transactions = [
        {"amount": 100, "status": "SUCCESS"},
        {"amount": 200, "status": "FAILED"},
        {"amount": 300, "status": "SUCCESS"},
    ]

    print(f"리스트 결과: {successful_amounts(transactions)}")
    stream = stream_amounts(transactions)
    print(f"제너레이터 첫 값: {next(stream)}")
    print(f"제너레이터 남은 값: {list(stream)}")


if __name__ == "__main__":
    main()
