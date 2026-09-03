#!/usr/bin/env python3
"""Basic Python 08: grouping and aggregation."""

from collections import defaultdict
from itertools import groupby


TRANSACTIONS = [
    {"tx_id": "TX-01", "category": "BOOKS", "amount": 12000},
    {"tx_id": "TX-02", "category": "ELECTRONICS", "amount": 85000},
    {"tx_id": "TX-03", "category": "BOOKS", "amount": 18000},
    {"tx_id": "TX-04", "category": "ELECTRONICS", "amount": 32000},
]


def group_with_dictionary(transactions: list[dict]) -> dict[str, list[dict]]:
    grouped = defaultdict(list)
    for transaction in transactions:
        grouped[transaction["category"]].append(transaction)
    return dict(grouped)


def summarize_groups(grouped: dict[str, list[dict]]) -> dict[str, int]:
    return {
        category: sum(item["amount"] for item in items)
        for category, items in grouped.items()
    }


def main() -> None:
    grouped = group_with_dictionary(TRANSACTIONS)
    print(f"딕셔너리 그룹: {grouped}")
    print(f"카테고리별 합계: {summarize_groups(grouped)}")

    sorted_transactions = sorted(TRANSACTIONS, key=lambda item: item["category"])
    grouped_iterator = groupby(
        sorted_transactions,
        key=lambda item: item["category"],
    )
    grouped_with_groupby = {
        category: list(items)
        for category, items in grouped_iterator
    }
    print(f"groupby 결과: {grouped_with_groupby}")


if __name__ == "__main__":
    main()
