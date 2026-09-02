#!/usr/bin/env python3
"""
Week 16 - Level 1 - 실습 01: 대용량 분산 원천 데이터 청크 생성 및 인제스천
"""
import os
import json

def generate_distributed_raw_chunks(output_dir: str = "distributed_staging", num_chunks: int = 4):
    os.makedirs(output_dir, exist_ok=True)
    generated_files = []

    for chunk_idx in range(1, num_chunks + 1):
        chunk_file = os.path.join(output_dir, f"part_{chunk_idx:04d}.jsonl")
        records = [
            {"event_id": f"EVT-{chunk_idx}-1", "user_id": "U101", "action": "CLICK", "amount": 0, "country": "KR"},
            {"event_id": f"EVT-{chunk_idx}-2", "user_id": "U102", "action": "PURCHASE", "amount": 89000, "country": "US"},
            {"event_id": f"EVT-{chunk_idx}-3", "user_id": "U101", "action": "PURCHASE", "amount": 150000, "country": "KR"}
        ]
        with open(chunk_file, "w", encoding="utf-8") as f:
            for r in records:
                f.write(json.dumps(r) + "\n")
        generated_files.append(chunk_file)

    print(f"📦 [Distributed Ingest] {num_chunks}개 분산 데이터 파티션 파일 생성 완료 in '{output_dir}'")
    return generated_files

def main():
    print("=" * 70)
    print("🚀 [Level 1-01] 대용량 분산 원천 데이터 인제스천")
    print("=" * 70)
    generate_distributed_raw_chunks()
    print("🎉 Level 1 - 01 실습 완료!")

if __name__ == "__main__":
    main()
