#!/usr/bin/env python3
"""
Week 08 - Level 2 - 실습 01: Dim Customer SCD Type 2 증분 적재 로직
"""
import sqlite3

def load_dim_customer_scd2(conn, incoming_updates: list, effective_date: str):
    cur = conn.cursor()
    
    cur.execute("""
        CREATE TABLE IF NOT EXISTS dim_customer_mart (
            customer_sk INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id TEXT NOT NULL,
            tier TEXT NOT NULL,
            city TEXT NOT NULL,
            effective_from TEXT NOT NULL,
            effective_to TEXT NOT NULL,
            is_current INTEGER NOT NULL
        );
    """)

    for cust in incoming_updates:
        cid = cust["customer_id"]
        tier = cust["tier"]
        city = cust["city"]

        # 기존 레코드 조회
        cur.execute("SELECT customer_sk, tier, city FROM dim_customer_mart WHERE customer_id = ? AND is_current = 1", (cid,))
        row = cur.fetchone()

        if row:
            old_sk, old_tier, old_city = row
            # 변경이 발생한 경우만 마감 후 신규 추가
            if old_tier != tier or old_city != city:
                cur.execute("UPDATE dim_customer_mart SET effective_to = ?, is_current = 0 WHERE customer_sk = ?", (effective_date, old_sk))
                cur.execute("""
                    INSERT INTO dim_customer_mart (customer_id, tier, city, effective_from, effective_to, is_current)
                    VALUES (?, ?, ?, ?, '9999-12-31', 1)
                """, (cid, tier, city, effective_date))
                print(f"  🔄 [SCD2 Update] {cid}: {old_tier}/{old_city} ➔ {tier}/{city}")
        else:
            # 신규 고객 등록
            cur.execute("""
                INSERT INTO dim_customer_mart (customer_id, tier, city, effective_from, effective_to, is_current)
                VALUES (?, ?, ?, ?, '9999-12-31', 1)
            """, (cid, tier, city, effective_date))
            print(f"  ✨ [SCD2 Insert] {cid}: 신규 고객 등록 ({tier}/{city})")

    conn.commit()

def main():
    print("=" * 70)
    print("🚀 [Level 2-01] Dim Customer SCD Type 2 증분 적재")
    print("=" * 70)
    conn = sqlite3.connect(":memory:")
    
    # 1차 적재
    load_dim_customer_scd2(conn, [
        {"customer_id": "C-1", "tier": "SILVER", "city": "Seoul"},
        {"customer_id": "C-2", "tier": "GOLD", "city": "Busan"}
    ], "2026-01-01")

    # 2차 변경 적재 (C-1 VIP 승급)
    load_dim_customer_scd2(conn, [
        {"customer_id": "C-1", "tier": "VIP", "city": "Seoul"},
        {"customer_id": "C-3", "tier": "SILVER", "city": "Incheon"}
    ], "2026-08-30")

    print("\n📊 최종 dim_customer_mart 레코드:")
    cur = conn.cursor()
    for r in cur.execute("SELECT customer_sk, customer_id, tier, city, effective_from, effective_to, is_current FROM dim_customer_mart"):
        print(f"  • {r}")
    
    conn.close()
    print("\n🎉 Level 2 - 01 실습 완료!")

if __name__ == "__main__":
    main()
