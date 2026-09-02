#!/usr/bin/env python3
"""
PostgreSQL 데이터베이스 테이블 생성 및 데이터 적재 ETL 파이프라인
"""
import os
import sys
import psycopg2

def run_etl():
    host = os.getenv("DB_HOST", "localhost")
    port = int(os.getenv("DB_PORT", "5432"))
    dbname = os.getenv("DB_NAME", "warehouse_db")
    user = os.getenv("DB_USER", "etl_user")
    password = os.getenv("DB_PASSWORD", "etl_password")
    batch_id = os.getenv("BATCH_RUN_ID", "DEFAULT_BATCH")

    print(f"🚀 ETL 작업 시작 (Batch ID: {batch_id})")
    print(f"🔌 PostgreSQL 연결 시도 ({host}:{port}/{dbname})...")

    try:
        conn = psycopg2.connect(
            host=host,
            port=port,
            dbname=dbname,
            user=user,
            password=password
        )
        cur = conn.cursor()
        print("✅ DB 연결 성공!")

        # 1. 테이블 생성 (DDL)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS user_activity_summary (
                batch_id VARCHAR(50),
                user_id VARCHAR(50),
                event_type VARCHAR(30),
                event_count INT,
                processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (batch_id, user_id, event_type)
            );
        """)

        # 2. 전처리 데이터 준비
        records = [
            (batch_id, "user_101", "LOGIN", 12),
            (batch_id, "user_102", "PURCHASE", 3),
            (batch_id, "user_103", "CLICK", 45),
            (batch_id, "user_101", "LOGOUT", 11)
        ]

        # 3. 데이터 멱등 적재 (UPSERT)
        upsert_query = """
            INSERT INTO user_activity_summary (batch_id, user_id, event_type, event_count)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (batch_id, user_id, event_type)
            DO UPDATE SET 
                event_count = EXCLUDED.event_count,
                processed_at = CURRENT_TIMESTAMP;
        """
        cur.executemany(upsert_query, records)
        conn.commit()
        print(f"✅ 총 {len(records)}건의 레코드가 정상적으로 적재/갱신되었습니다.")

        # 4. 검증 쿼리
        cur.execute("SELECT user_id, event_type, event_count FROM user_activity_summary WHERE batch_id = %s;", (batch_id,))
        rows = cur.fetchall()
        print("\n📊 적재 결과 검증:")
        for r in rows:
            print(f"  - User: {r[0]:<10} | Type: {r[1]:<10} | Count: {r[2]}")

        cur.close()
        conn.close()
        print("\n🎉 ETL 파이프라인 컨테이너 실행 완료!")

    except Exception as e:
        print(f"❌ ETL 실행 중 오류 발생: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    run_etl()
