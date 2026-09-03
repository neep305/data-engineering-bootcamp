#!/usr/bin/env python3
"""Basic Python 05: modules, imports, and the script entry point."""

from statistics import mean


def average_success_amount(amounts: list[float]) -> float:
    if not amounts:
        return 0.0
    return mean(amounts)


def main() -> None:
    amounts = [1200.0, 800.0, 1500.0]
    print(f"평균 성공 금액: {average_success_amount(amounts):,.1f}")


if __name__ == "__main__":
    main()
