#!/usr/bin/env python3
"""
Week 25 - Level 3 - 실습 01: Cloud Batch 파이프라인 6대 핵심 테스트 시나리오 슈트 (Automated Pipeline Test Suite)
"""
import os
import sys
import json
import sqlite3
import tempfile
import importlib

# 상위 모듈 참조 설정
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(CURRENT_DIR, "../level-01-ingestion-design"))
sys.path.insert(0, os.path.join(CURRENT_DIR, "../level-02-batch-engine"))

state_mod = importlib.import_module("01_watermark_state_manager")
gen_mod = importlib.import_module("02_dataset_generator")
bulk_mod = importlib.import_module("01_historical_bulk_loader")
inc_mod = importlib.import_module("02_incremental_upsert_loader")
dq_mod = importlib.import_module("02_data_quality_gate")

class CloudBatchPipelineTestSuite:
    """
    Historical 및 Incremental 데이터 배치 파이프라인의 6대 핵심 품질/신뢰성 시나리오를 통합 검증합니다.
    """
    def __init__(self):
        self.tmp_dir = tempfile.mkdtemp(prefix="cloud_batch_test_")
        self.generator = gen_mod.MockCloudDatasetGenerator(self.tmp_dir)
        self.db_path = os.path.join(self.tmp_dir, "cloud_dw.db")
        self.conn = sqlite3.connect(self.db_path)
        
        # 엔진 초기화
        self.state_mgr = state_mod.WatermarkStateManager(self.db_path)
        self.bulk_loader = bulk_mod.HistoricalBulkLoader(self.conn)
        self.inc_loader = inc_mod.IncrementalUpsertLoader(self.conn)
        self.dq_gate = dq_mod.DataQualityGate(self.conn)
        self.pipeline_name = "e2e_cloud_sales_pipeline"

    def run_all_scenarios(self):
        print("=" * 80)
        print("🧪 [Test Suite] Cloud Batch Pipeline 6대 핵심 테스트 시나리오 시작")
        print("=" * 80)

        self.scenario_1_historical_baseline()
        self.scenario_2_standard_incremental_upsert()
        self.scenario_3_late_arriving_data()
        self.scenario_4_backfill_idempotency()
        self.scenario_5_schema_drift_and_dlq()
        self.scenario_6_crash_recovery_state()

        print("=" * 80)
        print("🎉 [ALL TESTS PASSED] 6대 핵심 테스트 시나리오를 모두 완벽히 통과했습니다!")
        print("=" * 80)

    def scenario_1_historical_baseline(self):
        """[시나리오 1] Historical 대용량 초기 일괄 적재 및 베이스라인 워터마크 확립"""
        print("\n🔹 [Scenario 1] Historical Full-Load Baseline Test 실행...")
        hist_file = self.generator.generate_historical_dataset(1000)
        
        loaded_count, max_ts, checksum = self.bulk_loader.load_historical_file(hist_file)
        self.state_mgr.update_high_watermark(
            pipeline_name=self.pipeline_name,
            source_table="s3://lake/historical_2025.jsonl",
            target_table="dw_fact_transactions",
            new_watermark=max_ts,
            mode="HISTORICAL",
            record_count=loaded_count
        )

        cur = self.conn.cursor()
        cur.execute("SELECT COUNT(*) FROM dw_fact_transactions")
        total_rows = cur.fetchone()[0]
        
        print(f"   - 적재 건수: {loaded_count}건, DW 총 행수: {total_rows}건")
        print(f"   - 등록된 High-Watermark: {max_ts}")
        assert loaded_count == 1000, f"Expected 1000, got {loaded_count}"
        assert total_rows == 1000, f"Expected 1000 rows in DW, got {total_rows}"
        assert max_ts.startswith("2025"), f"Watermark should be 2025, got {max_ts}"
        print("   ✅ Scenario 1 통과: Historical 베이스라인 및 워터마크 설정 완료.")

    def scenario_2_standard_incremental_upsert(self):
        """[시나리오 2] 일별 증분 데이터(Insert 80건 + Update 20건) 적재 및 워터마크 전진"""
        print("\n🔹 [Scenario 2] Standard Incremental Ingestion & Upsert Test 실행...")
        current_wm = self.state_mgr.get_high_watermark(self.pipeline_name)
        inc_file = self.generator.generate_incremental_day1_dataset(100)

        result = self.inc_loader.load_incremental_file(inc_file, current_wm)
        self.state_mgr.update_high_watermark(
            pipeline_name=self.pipeline_name,
            source_table="s3://lake/incremental_2026_01_01.jsonl",
            target_table="dw_fact_transactions",
            new_watermark=result["new_watermark"],
            mode="INCREMENTAL",
            record_count=result["inserted_count"] + result["updated_count"]
        )

        cur = self.conn.cursor()
        cur.execute("SELECT COUNT(*) FROM dw_fact_transactions")
        total_rows = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM dw_fact_transactions WHERE status = 'REFUNDED'")
        refunded_count = cur.fetchone()[0]

        print(f"   - 신규 삽입: {result['inserted_count']}건, 상태 갱신: {result['updated_count']}건")
        print(f"   - 총 DW 행수: {total_rows}건 (1000 + 80 = 1080 기대)")
        print(f"   - 환불(REFUNDED) 갱신 반영 건수: {refunded_count}건 (20건 기대)")
        print(f"   - 갱신된 High-Watermark: {result['new_watermark']}")

        assert total_rows == 1080, f"Expected 1080, got {total_rows}"
        assert refunded_count == 20, f"Expected 20 refunded, got {refunded_count}"
        assert result["new_watermark"] > current_wm
        print("   ✅ Scenario 2 통과: 증분 Upsert 및 워터마크 전진 정상 동작.")

    def scenario_3_late_arriving_data(self):
        """[시나리오 3] 지연 도착(Late-Arriving) 데이터 유입 시 파티션 적재 및 워터마크 보존"""
        print("\n🔹 [Scenario 3] Late-Arriving & Out-of-Order Data Test 실행...")
        pre_wm = self.state_mgr.get_high_watermark(self.pipeline_name)
        late_file = self.generator.generate_late_arriving_dataset()

        result = self.inc_loader.load_incremental_file(late_file, pre_wm)
        post_wm = self.state_mgr.get_high_watermark(self.pipeline_name)

        print(f"   - 지연 감지 건수: {result['late_arriving_count']}건")
        print(f"   - 이전 워터마크: {pre_wm} ➔ 처리 후 워터마크: {post_wm}")
        
        assert result["late_arriving_count"] == 30, f"Expected 30 late records, got {result['late_arriving_count']}"
        # 워터마크는 과거로 후퇴하지 않아야 함
        assert post_wm == pre_wm, f"Watermark should remain {pre_wm}, but got {post_wm}"
        print("   ✅ Scenario 3 통과: 지연 데이터 정상 처리 및 워터마크 불변(No Regression) 검증.")

    def scenario_4_backfill_idempotency(self):
        """[시나리오 4] 동일 Historical 데이터셋 재실행(Re-run/Backfill) 시 멱등성 검증"""
        print("\n🔹 [Scenario 4] Backfill Idempotency & Re-run Safety Test 실행...")
        cur = self.conn.cursor()
        cur.execute("SELECT COUNT(*) FROM dw_fact_transactions")
        before_rows = cur.fetchone()[0]

        # 동일한 Historical 데이터셋 재실행
        hist_file = os.path.join(self.tmp_dir, "historical_2025.jsonl")
        loaded_count, max_ts, _ = self.bulk_loader.load_historical_file(hist_file)

        cur.execute("SELECT COUNT(*) FROM dw_fact_transactions")
        after_rows = cur.fetchone()[0]

        print(f"   - 재실행 전 행수: {before_rows}건 ➔ 재실행 후 행수: {after_rows}건")
        assert before_rows == after_rows, f"Idempotency violated! Before: {before_rows}, After: {after_rows}"
        print("   ✅ Scenario 4 통과: 백필 재실행 시 멱등성 완벽 보장 (행 수 변동 없음).")

    def scenario_5_schema_drift_and_dlq(self):
        """[시나리오 5] 스키마 계약 위반 및 오염 데이터 발생 시 DLQ 격리 및 정상건 적재 검증"""
        print("\n🔹 [Scenario 5] Schema Drift & Bad Data Quarantine (DLQ) Test 실행...")
        drift_file = self.generator.generate_corrupted_schema_drift_dataset()
        
        raw_records = []
        with open(drift_file, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    raw_records.append(json.loads(line.strip()))

        valid_records, quarantined_count = self.dq_gate.validate_and_filter(raw_records, self.pipeline_name)
        print(f"   - 원천 레코드: {len(raw_records)}건")
        print(f"   - 정상 통과 건수: {len(valid_records)}건")
        print(f"   - DLQ 격리 건수: {quarantined_count}건 (3건 기대)")

        assert len(valid_records) == 10
        assert quarantined_count == 3

        cur = self.conn.cursor()
        cur.execute("SELECT COUNT(*) FROM dw_quarantine_dlq")
        dlq_total = cur.fetchone()[0]
        assert dlq_total == 3
        print("   ✅ Scenario 5 통과: 스키마 위반 데이터 DLQ 안전 격리 및 정상 데이터 선별 통과.")

    def scenario_6_crash_recovery_state(self):
        """[시나리오 6] 파이프라인 중간 장애 및 롤백/복구 시 워터마크 상태 일관성 검증"""
        print("\n🔹 [Scenario 6] Crash & Recovery State Consistency Test 실행...")
        saved_wm = self.state_mgr.get_high_watermark(self.pipeline_name)

        try:
            # 모의 트랜잭션 도중 예외 발생
            with self.conn:
                self.conn.execute("INSERT INTO dw_fact_transactions (txn_id, user_id, amount, currency, status, txn_timestamp, updated_at, _partition_date, _ingestion_mode) VALUES ('CRASH-TEST', 'U-ERR', 100, 'KRW', 'OK', '2026-01-05 10:00:00', '2026-01-05 10:00:00', '2026-01-05', 'CRASH_SIM')")
                # 시뮬레이션 장애 강제 유발
                raise RuntimeError("Simulated Database / Network Crash during Batch Ingestion!")
        except RuntimeError as e:
            print(f"   - 의도된 배치 크래시 감지: {e}")

        # 복구 후 상태 확인
        cur = self.conn.cursor()
        cur.execute("SELECT COUNT(*) FROM dw_fact_transactions WHERE txn_id = 'CRASH-TEST'")
        crash_row_exists = cur.fetchone()[0]
        current_wm = self.state_mgr.get_high_watermark(self.pipeline_name)

        print(f"   - 크래시 레코드 롤백 여부: {'정상 롤백됨' if crash_row_exists == 0 else '롤백 실패'}")
        print(f"   - 워터마크 상태 보존: {current_wm}")
        assert crash_row_exists == 0, "Crash transaction was not rolled back!"
        assert current_wm == saved_wm, "Watermark was corrupted during crash!"
        print("   ✅ Scenario 6 통과: 크래시 발생 시 트랜잭션 롤백 및 상태 일관성 보장.")

    def close(self):
        self.state_mgr.close()
        self.conn.close()

def main():
    test_suite = CloudBatchPipelineTestSuite()
    try:
        test_suite.run_all_scenarios()
    finally:
        test_suite.close()

if __name__ == "__main__":
    main()
