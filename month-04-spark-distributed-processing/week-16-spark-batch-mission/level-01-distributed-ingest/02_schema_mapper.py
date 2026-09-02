#!/usr/bin/env python3
"""
Week 16 - Level 1 - 실습 02: 분산 파티션 파일 병렬 스키마 파싱 및 타입 표준화
"""
import glob
import json
import os

def parse_and_validate_partitions(staging_dir: str = "distributed_staging") -> list:
    print(f"🧹 [Schema Mapper] '{staging_dir}' 디렉터리 내 파티션 병렬 파싱 시작...")
    files = glob.glob(os.path.join(staging_dir, "part_*.jsonl"))
    valid_dataset = []

    for fpath in sorted(files):
        with open(fpath, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip(): continue
                row = json.loads(line)
                # 스키마 캐스팅 및 매핑
                mapped_row = {
                    "event_id": str(row["event_id"]),
                    "user_id": str(row["user_id"]),
                    "action": str(row["action"]),
                    "amount_usd": float(row["amount"]) / 1350.0 if row["country"] == "KR" else float(row["amount"]),
                    "country": str(row["country"])
                }
                valid_dataset.append(mapped_row)

    print(f"✅ 총 {len(files)}개 파티션에서 {len(valid_dataset)}건 정제 완료")
    return valid_dataset

def main():
    print("=" * 70)
    print("🚀 [Level 1-02] 분산 스키마 매핑 및 통화 정규화")
    print("=" * 70)
    staging = "distributed_staging"
    if not os.path.exists(staging):
        from importlib import import_module
        import sys
        sys.path.append(os.path.dirname(__file__))
        import_module("01_distributed_raw_ingest").generate_distributed_raw_chunks(staging)

    res = parse_and_validate_partitions(staging)
    print(f"샘플 레코드: {res[0]}")
    print("🎉 Level 1 - 02 실습 완료!")

if __name__ == "__main__":
    main()
