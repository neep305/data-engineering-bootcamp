#!/usr/bin/env python3
"""
Week 11 - Level 4 - 실습 02: dbt Production CLI Orchestrator (run + test + docs)
"""
import sqlite3
import os
import json

class DbtProductionOrchestrator:
    def __init__(self, db_path=":memory:"):
        self.conn = sqlite3.connect(db_path)
        self.cur = self.conn.cursor()

    def dbt_seed(self):
        print("\n🌱 [dbt seed] 정적 룩업 및 시드 데이터 로드...")
        self.cur.execute("CREATE TABLE IF NOT EXISTS country_codes (country_code TEXT PRIMARY KEY, country_name TEXT)")
        self.cur.executemany("INSERT OR IGNORE INTO country_codes VALUES (?, ?)", [("KR", "South Korea"), ("US", "United States")])
        self.conn.commit()

    def dbt_run_incremental(self):
        print("\n⚙️ [dbt run] Incremental Mart 모델 멱등적 증분 실행...")
        self.cur.execute("""
            CREATE TABLE IF NOT EXISTS fct_events_incremental (
                event_id TEXT PRIMARY KEY,
                user_id TEXT,
                event_time TEXT,
                event_name TEXT
            )
        """)
        # 1차 실행
        self.cur.execute("""
            INSERT OR REPLACE INTO fct_events_incremental VALUES 
                ('E1', 'U1', '2026-08-30 10:00:00', 'CLICK'),
                ('E2', 'U2', '2026-08-30 10:05:00', 'PURCHASE')
        """)
        self.conn.commit()
        print("  ✅ 2건의 신규 이벤트 마트 병합(Merge) 완료")

    def dbt_test(self):
        print("\n🧪 [dbt test] 데이터 품질 Assertion 테스트 실행...")
        self.cur.execute("SELECT COUNT(*) FROM fct_events_incremental WHERE event_id IS NULL")
        assert self.cur.fetchone()[0] == 0, "Null PK 발견"
        print("  🟢 not_null(fct_events_incremental.event_id) PASS")

    def dbt_docs_generate(self):
        print("\n📚 [dbt docs generate] 데이터 카탈로그 및 계보(Lineage Graph) 메타데이터 생성...")
        manifest = {
            "metadata": {"dbt_version": "1.8.0", "project_name": "de_bootcamp_dbt"},
            "nodes": {
                "model.staging.stg_orders": {"depends_on": ["source.raw_data.orders"], "materialized": "view"},
                "model.marts.fct_daily_sales": {"depends_on": ["model.staging.stg_orders"], "materialized": "table"}
            }
        }
        print(f"  ✨ Manifest 생성 완료 ({len(manifest['nodes'])} nodes)")
        return manifest

def main():
    print("=" * 75)
    print("🚀 [dbt Enterprise Pipeline] CI/CD 환경에서의 dbt 자동화 오케스트레이션")
    print("=" * 75)

    orch = DbtProductionOrchestrator()
    orch.dbt_seed()
    orch.dbt_run_incremental()
    orch.dbt_test()
    orch.dbt_docs_generate()

    print("\n🎉 Week 11 전체 dbt 실습 완료!")

if __name__ == "__main__":
    main()
