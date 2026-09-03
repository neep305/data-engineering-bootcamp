#!/usr/bin/env python3
"""Basic Python 06: classes, instances, and methods."""


class Transaction:
    def __init__(self, tx_id: str, amount: float) -> None:
        self.tx_id = tx_id
        self.amount = amount

    def apply_discount(self, rate: float) -> None:
        self.amount *= 1 - rate

    def summary(self) -> str:
        return f"{self.tx_id}: {self.amount:,.0f}원"


def main() -> None:
    transaction = Transaction("TX-01", 10000)
    transaction.apply_discount(0.1)
    print(transaction.summary())


if __name__ == "__main__":
    main()
