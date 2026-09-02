#!/usr/bin/env python3
"""
Week 22 - Level 1 - 실습 01: Lakehouse ACID 트랜잭션 및 낙관적 동시성 제어(OCC)
"""
class MockLakehouseTable:
    def __init__(self, table_name: str):
        self.table_name = table_name
        self.version = 0
        self.records = []

    def commit_transaction(self, base_version: int, new_data: list, operation: str = "APPEND") -> bool:
        if base_version != self.version:
            print(f"🚨 [OCC Conflict] 버전 불일치 감지 (Base: v{base_version}, Current: v{self.version}) ➔ 트랜잭션 롤백 및 재시도 필요!")
            return False
        
        self.version += 1
        self.records.extend(new_data)
        print(f"✅ [ACID Commit v{self.version}] Op: {operation} | {len(new_data)}건 반영 완료")
        return True

def main():
    print("=" * 75)
    print("🚀 [Lakehouse ACID & OCC] 낙관적 동시성 제어 및 원자적 커밋 시뮬레이터")
    print("=" * 75)

    table = MockLakehouseTable("delta_customer_silver")
    
    # 1. Job A 정상 커밋
    table.commit_transaction(base_version=0, new_data=[{"id": 1, "name": "Alice"}], operation="APPEND")

    # 2. Job B가 과거 버전(v0)을 기준으로 커밋 시도 시 OCC 충돌 발생
    table.commit_transaction(base_version=0, new_data=[{"id": 2, "name": "Bob"}], operation="APPEND")

    # 3. 최신 버전(v1) 확인 후 재시도 성공
    table.commit_transaction(base_version=1, new_data=[{"id": 2, "name": "Bob"}], operation="APPEND")

    print("\n🎉 Level 1 - 01 실습 완료!")

if __name__ == "__main__":
    main()
