#!/usr/bin/env python3
"""
Week 14 - Level 3 - 실습 02: PySpark explode() 함수를 활용한 배열 평탄화 (1:N Flatten)
"""
def simulate_spark_explode():
    print("=" * 75)
    print("🚀 [PySpark explode()] 주문 내 품목 리스트(Array) 1:N 행 분기 평탄화")
    print("=" * 75)

    orders_with_items = [
        {"order_id": "ORD-1", "user_id": "U1", "items": [{"item_id": "IT-A", "qty": 2}, {"item_id": "IT-B", "qty": 1}]},
        {"order_id": "ORD-2", "user_id": "U2", "items": [{"item_id": "IT-C", "qty": 5}]}
    ]

    # df.select(col("order_id"), col("user_id"), explode(col("items")).alias("item"))
    flattened = []
    for o in orders_with_items:
        for it in o["items"]:
            flattened.append({
                "order_id": o["order_id"],
                "user_id": o["user_id"],
                "item_id": it["item_id"],
                "qty": it["qty"]
            })

    print("📊 [Exploded Rows] 평탄화된 단일 품목 레코드 테이블:")
    print(f"{'Order ID':<10} | {'User ID':<10} | {'Item ID':<10} | {'Qty':<5}")
    print("-" * 45)
    for r in flattened:
        print(f"{r['order_id']:<10} | {r['user_id']:<10} | {r['item_id']:<10} | {r['qty']:<5}")

def main():
    simulate_spark_explode()
    print("\n🎉 Level 3 - 02 실습 완료!")

if __name__ == "__main__":
    main()
