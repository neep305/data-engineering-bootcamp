#!/usr/bin/env python3
"""
Week 11 - Level 4: dbt Production Orchestrator (REAL dbt CLI)

프로덕션 dbt 자동화 패턴(seed ➔ run ➔ test ➔ docs generate)을 실제 `dbt` CLI로
실행합니다. 특히 fct_events_incremental(materialized='incremental', merge 전략)이
두 번째 run에서 신규 슬라이스만 처리하는지 행 수로 검증합니다.
"""
import os
import subprocess
import sys

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DUCKDB_PATH = os.path.join(PROJECT_DIR, "week11.duckdb")


class DbtProductionOrchestrator:
    def run_dbt(self, args, check=True):
        cmd = ["dbt"] + args + ["--profiles-dir", PROJECT_DIR]
        print(f"\n$ {' '.join(cmd)} (cwd={PROJECT_DIR})\n")
        result = subprocess.run(cmd, cwd=PROJECT_DIR, capture_output=True, text=True)
        print(result.stdout)
        if check and result.returncode != 0:
            print(result.stderr, file=sys.stderr)
            raise SystemExit(f"dbt {' '.join(args)} 실패 (exit {result.returncode})")
        return result

    def count(self, table):
        import duckdb
        con = duckdb.connect(DUCKDB_PATH, read_only=True)
        try:
            return con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        finally:
            con.close()

    def insert_late_event(self, event_id, event_time):
        import duckdb
        con = duckdb.connect(DUCKDB_PATH)
        try:
            con.execute(
                "INSERT INTO raw_events VALUES (?, 'U9', ?, 'PURCHASE', '{}')",
                [event_id, event_time],
            )
        finally:
            con.close()

    def dbt_seed(self):
        print("\n🌱 [dbt seed] CSV 시드(raw_orders, raw_events) 로드")
        self.run_dbt(["seed", "--full-refresh"])

    def dbt_run(self):
        print("\n⚙️  [dbt run] 전체 모델 빌드")
        self.run_dbt(["run"])

    def dbt_run_incremental_demo(self):
        print("\n🔁 [Incremental 검증] 두 번째 run이 신규 슬라이스만 처리하는지 확인")
        before = self.count("fct_events_incremental")
        print(f"  • 1차 빌드 후 fct_events_incremental 행 수: {before}")

        # 지연 도착(late-arriving) 이벤트를 원천 테이블에 1건 추가
        self.insert_late_event("E-LATE-1", "2026-09-05 09:00:00")
        print("  • 원천(raw_events)에 신규 이벤트 1건 추가 (event_time=2026-09-05)")

        self.run_dbt(["run", "--select", "fct_events_incremental"])
        after = self.count("fct_events_incremental")
        print(f"  • 2차 증분 run 후 행 수: {after} (증분 처리된 신규 슬라이스: {after - before})")
        assert after - before == 1, "증분 모델이 신규 슬라이스만 처리하지 않았습니다"
        print("  🟢 is_incremental() 필터가 신규 1건만 병합함을 확인")

    def dbt_test(self):
        print("\n🧪 [dbt test] 데이터 품질 Assertion")
        self.run_dbt(["test"])

    def dbt_docs_generate(self):
        print("\n📚 [dbt docs generate] 데이터 카탈로그 & Lineage 메타데이터 생성")
        self.run_dbt(["docs", "generate"])
        catalog = os.path.join(PROJECT_DIR, "target", "catalog.json")
        manifest = os.path.join(PROJECT_DIR, "target", "manifest.json")
        print(f"  ✨ 생성됨: {catalog}")
        print(f"  ✨ 생성됨: {manifest}")


def main():
    print("=" * 75)
    print("🚀 [dbt Enterprise Pipeline] CI/CD dbt 자동화 (실제 dbt CLI)")
    print("=" * 75)

    orch = DbtProductionOrchestrator()
    orch.dbt_seed()
    orch.dbt_run()
    orch.dbt_run_incremental_demo()
    orch.dbt_test()
    orch.dbt_docs_generate()

    print("\n🎉 Week 11 전체 dbt 프로덕션 실습 완료! (실제 dbt seed/run/test/docs)")


if __name__ == "__main__":
    main()
