"""관계형 스키마의 관계, 제약조건, JOIN 결과를 메모리 SQLite로 검증합니다."""

import sqlite3
from pathlib import Path


def expect_integrity_error(connection, statement, parameters):
    try:
        connection.execute(statement, parameters)
    except sqlite3.IntegrityError:
        return
    raise AssertionError(f"제약조건이 잘못된 데이터를 허용했습니다: {statement}")


def main():
    schema_path = Path(__file__).with_name("01_order_schema.sql")
    assert schema_path.exists(), "01_order_schema.sql 스키마가 필요합니다."
    connection = sqlite3.connect(":memory:")
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(schema_path.read_text(encoding="utf-8"))
        connection.execute("INSERT INTO customers VALUES (1, 'buyer@example.com', 'Kim')")
        connection.executemany(
            "INSERT INTO products VALUES (?, ?, ?, ?)",
            [(10, "SKU-10", "Notebook", 1200), (20, "SKU-20", "Pen", 500)],
        )
        connection.executemany(
            "INSERT INTO orders VALUES (?, ?, ?, ?)",
            [(100, 1, "2026-10-01", "PAID"), (101, 1, "2026-10-02", "CREATED")],
        )
        connection.executemany(
            "INSERT INTO order_items VALUES (?, ?, ?, ?, ?)",
            [(100, 1, 10, 2, 1000), (100, 2, 20, 1, 500), (101, 1, 10, 1, 1200)],
        )
        connection.execute("INSERT INTO customer_profiles VALUES (1, 'Seoul')")

        invalid_cases = [
            ("INSERT INTO orders VALUES (?, ?, ?, ?)", (102, 999, "2026-10-03", "PAID")),
            ("INSERT INTO orders VALUES (?, ?, ?, ?)", (102, None, "2026-10-03", "PAID")),
            ("INSERT INTO orders VALUES (?, ?, ?, ?)", (102, 1, "2026-10-03", "UNKNOWN")),
            ("INSERT INTO customers VALUES (?, ?, ?)", (2, "buyer@example.com", "Lee")),
            ("INSERT INTO customer_profiles VALUES (?, ?)", (1, "Busan")),
            ("INSERT INTO customer_profiles VALUES (?, ?)", (999, "Busan")),
            ("INSERT INTO order_items VALUES (?, ?, ?, ?, ?)", (999, 1, 10, 1, 1000)),
            ("INSERT INTO order_items VALUES (?, ?, ?, ?, ?)", (100, 3, 999, 1, 1000)),
            ("INSERT INTO order_items VALUES (?, ?, ?, ?, ?)", (100, 1, 10, 1, 1000)),
            ("INSERT INTO order_items VALUES (?, ?, ?, ?, ?)", (100, 3, 10, 0, 1000)),
            ("INSERT INTO order_items VALUES (?, ?, ?, ?, ?)", (100, 3, 10, 1, -1)),
            ("DELETE FROM customers WHERE customer_id = ?", (1,)),
        ]
        for statement, parameters in invalid_cases:
            expect_integrity_error(connection, statement, parameters)

        totals = connection.execute(
            "SELECT orders.order_id, SUM(order_items.quantity * order_items.unit_price) "
            "FROM orders JOIN order_items ON orders.order_id = order_items.order_id "
            "GROUP BY orders.order_id ORDER BY orders.order_id"
        ).fetchall()
        assert totals == [(100, 2500), (101, 1200)], totals
        connection.execute("UPDATE products SET current_price = 1500 WHERE product_id = 10")
        historical_price = connection.execute(
            "SELECT unit_price FROM order_items WHERE order_id = 100 AND line_number = 1"
        ).fetchone()[0]
        assert historical_price == 1000, historical_price
        assert connection.execute("PRAGMA foreign_key_check").fetchall() == []
        print(f"관계형 스키마 검증 완료: 제약조건 {len(invalid_cases)}개, 주문별 합계 {totals}")
        print("SQLite 로컬 검증입니다. PostgreSQL 호환성 검증은 포함하지 않습니다.")
    finally:
        connection.close()


if __name__ == "__main__":
    main()