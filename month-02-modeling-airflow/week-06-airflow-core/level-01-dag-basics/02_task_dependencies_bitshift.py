#!/usr/bin/env python3
"""
Week 06 - Level 1 - 실습 02: 비트시프트 연산자(>>, <<) 및 복합 태스크 분기/병렬 의존성 설정
"""
class MockTask:
    def __init__(self, task_id):
        self.task_id = task_id
        self.downstream = []
        self.upstream = []

    def __rshift__(self, other):
        if isinstance(other, list):
            for item in other:
                self.downstream.append(item)
                item.upstream.append(self)
        else:
            self.downstream.append(other)
            other.upstream.append(self)
        return other

    def __lshift__(self, other):
        if isinstance(other, list):
            for item in other:
                item.downstream.append(self)
                self.upstream.append(item)
        else:
            other.downstream.append(self)
            self.upstream.append(other)
        return other

def main():
    print("=" * 70)
    print("🚀 [Task Dependencies] 비트시프트 연산자 및 병렬 팬아웃(Fan-out)/팬인(Fan-in)")
    print("=" * 70)

    # 1. 태스크 정의
    start = MockTask("start")
    extract_users = MockTask("extract_users")
    extract_orders = MockTask("extract_orders")
    extract_products = MockTask("extract_products")
    join_transform = MockTask("join_transform")
    load_warehouse = MockTask("load_warehouse")
    end = MockTask("end")

    # 2. 병렬 의존성 설정 (Fan-out & Fan-in)
    # start ➔ [3개 추출 태스크 병렬 실행] ➔ join_transform ➔ load_warehouse ➔ end
    start >> [extract_users, extract_orders, extract_products] >> join_transform >> load_warehouse >> end

    print(f"📌 '{start.task_id}' 다음 실행 태스크 (Fan-out): {[t.task_id for t in start.downstream]}")
    print(f"📌 '{join_transform.task_id}' 선행 완료 필요 태스크 (Fan-in): {[t.task_id for t in join_transform.upstream]}")
    print(f"📌 '{load_warehouse.task_id}' 후속 태스크: {[t.task_id for t in load_warehouse.downstream]}")

    print("\n✅ 비트시프트 의존성 그래프가 정상적으로 구축되었습니다.")
    print("🎉 Level 1 - 02 실습 완료!")

if __name__ == "__main__":
    main()
