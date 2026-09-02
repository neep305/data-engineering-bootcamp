#!/usr/bin/env python3
"""
Level 4 - 실습 02: 커스텀 컨텍스트 매니저 (Context Manager)를 활용한 안전한 트랜잭션 관리
"""
import sqlite3
from typing import Optional

class DatabaseTransactionManager:
    """예외 발생 시 자동 ROLLBACK, 성공 시 자동 COMMIT 및 Connection 종료를 보장하는 컨텍스트 매니저"""
    def __init__(self, db_path: str = ":memory:"):
        self.db_path = db_path
        self.conn: Optional[sqlite3.Connection] = None

    def __enter__(self) -> sqlite3.Cursor:
        self.conn = sqlite3.connect(self.db_path)
        print("🔌 [Context Manager] DB 커넥션 오픈 & 트랜잭션 시작")
        return self.conn.cursor()

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            print(f"⚠️ [Context Manager] 예외 감지 ({exc_val}) -> 🔄 트랜잭션 ROLLBACK 수행!")
            if self.conn:
                self.conn.rollback()
        else:
            print("✅ [Context Manager] 작업 성공 -> 💾 트랜잭션 COMMIT 수행!")
            if self.conn:
                self.conn.commit()
        
        if self.conn:
            self.conn.close()
            print("🔒 [Context Manager] DB 커넥션 안전하게 종료(Closed)")
        
        # False를 반환하여 호출자에게 예외를 전파
        return False

def main():
    print("=" * 70)
    print("🚀 [Context Manager] DB 트랜잭션 안전성 실습")
    print("=" * 70)

    # 1. 정상 커밋 시나리오
    print("\n--- [시나리오 1: 정상 실행 및 자동 커밋] ---")
    with DatabaseTransactionManager() as cur:
        cur.execute("CREATE TABLE balance (account_id TEXT, amount INT);")
        cur.execute("INSERT INTO balance VALUES ('ACC_01', 10000);")
        print("  📝 정상 데이터 삽입 실행 완료")

    # 2. 에러 롤백 시나리오
    print("\n--- [시나리오 2: 중간 오류 발생 및 자동 롤백] ---")
    try:
        with DatabaseTransactionManager() as cur:
            cur.execute("CREATE TABLE balance (account_id TEXT, amount INT);")
            cur.execute("INSERT INTO balance VALUES ('ACC_02', 50000);")
            print("  📝 1단계 데이터 삽입 완료")
            raise ValueError("강제 비즈니스 로직 검증 실패 에러!")
    except ValueError as e:
        print(f"  🛑 외부 핸들러에서 에러 포착: {e}")

    print("\n🎉 Level 4 - 02 실습 완료!")

if __name__ == "__main__":
    main()
