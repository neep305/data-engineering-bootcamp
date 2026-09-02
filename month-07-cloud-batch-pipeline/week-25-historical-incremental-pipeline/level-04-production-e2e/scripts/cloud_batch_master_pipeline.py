#!/usr/bin/env python3
"""
Week 25 - Level 4: 엔터프라이즈 클라우드 배치 마스터 파이프라인 (Master Cloud Batch Orchestrator)
"""
import os
import sys
import json
import sqlite3
import argparse
from datetime import datetime
import importlib

# 상위 레벨 모듈 임포트
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
WEEK_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, "../.."))

sys.path.insert(0, os.path.join(WEEK_ROOT, "level-01-ingestion-design"))
sys.path.insert(0, os.path.join(WEEK_ROOT, "level-02-batch-engine"))
sys.path.insert(0, os.path.join(WEEK_ROOT, "level-03-test-scenarios"))

state_mod = importlib.import_module("01_watermark_state_manager")
bulk_mod = importlib.import_module("01_historical_bulk_loader")
inc_mod = importlib.import_module("02_incremental_upsert_loader")
dq_mod = importlib.import_module("02_data_quality_gate")

class CloudBatchMasterPipeline:
    """
    Historical, Incremental, Backfill 모드를 모두 지원하며,
    품질 게이트(DQ Gate) 및 상태 관리(Watermark State)를 통합 지휘하는 마스터 파이프라인입니다.
    """
    def __init__(self, db_path: str = "cloud_dw_production.db"):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.pipeline_name = "production_sales_batch_pipeline"
        
        self.state_mgr = state_mod.WatermarkStateManager(db_path)
        self.bulk_loader = bulk_mod.HistoricalBulkLoader(self.conn)
        self.inc_loader = inc_mod.IncrementalUpsertLoader(self.conn)
        self.dq_gate = dq_mod.DataQualityGate(self.conn)

    def run_historical(self, input_file: str):
        print(f"🚀 [HISTORICAL MODE] 과거 데이터 대용량 적재 시작: {input_file}")
        if not os.path.exists(input_file):
            raise FileNotFoundError(f"Input file not found: {input_file}")

        # 1. 파일 읽기 및 품질 게이트 검증
        raw_records = []
        with open(input_file, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    raw_records.append(json.loads(line.strip()))
        
        valid_records, quarantined_count = self.dq_gate.validate_and_filter(raw_records, self.pipeline_name)
        print(f"   - 원천 건수: {len(raw_records)}건 (정상: {len(valid_records)}건, DLQ 격리: {quarantined_count}건)")

        # 2. 임시 검증 파일 생성 후 벌크 적재
        tmp_valid_file = input_file + ".valid.tmp"
        with open(tmp_valid_file, "w", encoding="utf-8") as f:
            for r in valid_records:
                f.write(json.dumps(r) + "\n")

        loaded_count, max_ts, checksum = self.bulk_loader.load_historical_file(tmp_valid_file)
        os.remove(tmp_valid_file)

        # 3. High-Watermark 상태 등록 (기존 워터마크가 없거나 더 최신인 경우에만 갱신)
        current_wm = self.state_mgr.get_high_watermark(self.pipeline_name)
        if not current_wm or max_ts > current_wm:
            self.state_mgr.update_high_watermark(
                pipeline_name=self.pipeline_name,
                source_table=input_file,
                target_table="dw_fact_transactions",
                new_watermark=max_ts,
                mode="HISTORICAL",
                record_count=loaded_count
            )
        print(f"✅ [HISTORICAL 완료] 적재 건수: {loaded_count}건 | 워터마크: {max_ts} | 체크섬: {checksum[:16]}...")

    def run_incremental(self, input_file: str):
        print(f"🚀 [INCREMENTAL MODE] 증분 변경분 적재 시작: {input_file}")
        if not os.path.exists(input_file):
            raise FileNotFoundError(f"Input file not found: {input_file}")

        current_wm = self.state_mgr.get_high_watermark(self.pipeline_name)
        print(f"   - 현재 High-Watermark: {current_wm}")

        # 1. 품질 게이트 검증
        raw_records = []
        with open(input_file, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    raw_records.append(json.loads(line.strip()))
        
        valid_records, quarantined_count = self.dq_gate.validate_and_filter(raw_records, self.pipeline_name)
        print(f"   - 원천 건수: {len(raw_records)}건 (정상: {len(valid_records)}건, DLQ 격리: {quarantined_count}건)")

        # 2. 유효 데이터 파일 저장 후 Upsert
        tmp_valid_file = input_file + ".valid.tmp"
        with open(tmp_valid_file, "w", encoding="utf-8") as f:
            for r in valid_records:
                f.write(json.dumps(r) + "\n")

        result = self.inc_loader.load_incremental_file(tmp_valid_file, current_wm or "")
        os.remove(tmp_valid_file)

        # 3. High-Watermark 갱신 (워터마크 후퇴 방지)
        if not current_wm or result["new_watermark"] > current_wm:
            self.state_mgr.update_high_watermark(
                pipeline_name=self.pipeline_name,
                source_table=input_file,
                target_table="dw_fact_transactions",
                new_watermark=result["new_watermark"],
                mode="INCREMENTAL",
                record_count=result["inserted_count"] + result["updated_count"]
            )
        print(f"✅ [INCREMENTAL 완료] 신규 삽입: {result['inserted_count']}건 | 갱신: {result['updated_count']}건 | 지연: {result['late_arriving_count']}건 | 신규 워터마크: {result['new_watermark']}")

    def run_backfill(self, input_file: str, start_date: str, end_date: str):
        print(f"🚀 [BACKFILL MODE] 과거 구간({start_date} ~ {end_date}) 백필 적재 시작: {input_file}")
        if not os.path.exists(input_file):
            raise FileNotFoundError(f"Input file not found: {input_file}")

        # 1. 파일 검증
        raw_records = []
        with open(input_file, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    raw_records.append(json.loads(line.strip()))
        
        valid_records, quarantined_count = self.dq_gate.validate_and_filter(raw_records, self.pipeline_name)
        
        tmp_valid_file = input_file + ".valid.tmp"
        with open(tmp_valid_file, "w", encoding="utf-8") as f:
            for r in valid_records:
                f.write(json.dumps(r) + "\n")

        # 2. 멱등 벌크 적재 (기존의 더 최신 레코드는 보존)
        loaded_count, max_ts, checksum = self.bulk_loader.load_historical_file(tmp_valid_file)
        os.remove(tmp_valid_file)

        print(f"✅ [BACKFILL 완료] {start_date} ~ {end_date} 멱등 재적재 완료 (처리 건수: {loaded_count}건, 체크섬: {checksum[:16]}...).")

    def print_status(self):
        cur = self.conn.cursor()
        cur.execute("SELECT COUNT(*) FROM dw_fact_transactions")
        total_dw = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM dw_quarantine_dlq")
        total_dlq = cur.fetchone()[0]
        state = self.state_mgr.get_state_summary(self.pipeline_name)

        print("\n" + "=" * 60)
        print("📊 [Cloud Batch Platform Production Status]")
        print("=" * 60)
        print(f"🏢 파이프라인 명: {self.pipeline_name}")
        print(f"📦 타겟 DW 행수: {total_dw:,} 건")
        print(f"🚨 DLQ 격리 행수: {total_dlq:,} 건")
        if state:
            print(f"⏱️ High-Watermark: {state['high_watermark']}")
            print(f"🏷️ 최근 실행 모드: {state['last_execution_mode']}")
            print(f"🕒 최종 갱신 시각: {state['updated_at']}")
        else:
            print("⚠️ 등록된 워터마크 상태 없음.")
        print("=" * 60 + "\n")

    def close(self):
        self.state_mgr.close()
        self.conn.close()

def main():
    parser = argparse.ArgumentParser(description="Enterprise Cloud Batch Master Pipeline")
    parser.add_argument("--mode", choices=["historical", "incremental", "backfill"], help="Execution mode")
    parser.add_argument("--input", type=str, help="Input data file path")
    parser.add_argument("--start-date", type=str, help="Backfill start date (YYYY-MM-DD)")
    parser.add_argument("--end-date", type=str, help="Backfill end date (YYYY-MM-DD)")
    parser.add_argument("--db", type=str, default="cloud_dw_production.db", help="Target SQLite DB path")
    parser.add_argument("--status", action="store_true", help="Print pipeline status")

    args = parser.parse_args()
    pipeline = CloudBatchMasterPipeline(args.db)

    try:
        if args.status:
            pipeline.print_status()
        elif args.mode == "historical":
            if not args.input:
                raise ValueError("--input path is required for historical mode")
            pipeline.run_historical(args.input)
            pipeline.print_status()
        elif args.mode == "incremental":
            if not args.input:
                raise ValueError("--input path is required for incremental mode")
            pipeline.run_incremental(args.input)
            pipeline.print_status()
        elif args.mode == "backfill":
            if not args.input:
                raise ValueError("--input path is required for backfill mode")
            pipeline.run_backfill(args.input, args.start_date or "2025-01-01", args.end_date or "2025-12-31")
            pipeline.print_status()
        else:
            parser.print_help()
    finally:
        pipeline.close()

if __name__ == "__main__":
    main()
