#!/usr/bin/env python3
"""Basic Python 04: exceptions and file I/O."""

from pathlib import Path


def read_amount(path: Path) -> list[float]:
    amounts = []
    with path.open(encoding="utf-8") as file:
        for line_number, line in enumerate(file, 1):
            try:
                amounts.append(float(line.strip()))
            except ValueError:
                print(f"{line_number}행은 숫자가 아니어서 건너뜁니다.")
    return amounts


def main() -> None:
    sample_path = Path("basic_amounts.txt")
    sample_path.write_text("1200.5\ninvalid\n800\n", encoding="utf-8")
    try:
        amounts = read_amount(sample_path)
        print(f"정상 금액 합계: {sum(amounts):,.1f}")
    finally:
        sample_path.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
