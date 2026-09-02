#!/usr/bin/env python3
"""
Level 2 - 실습 02: 대용량 CSV 파일 청크(Chunk) 단위 스트리밍 처리
"""
import os
import csv
from typing import Generator, List, Dict

SAMPLE_CSV_PATH = "sample_large_transactions.csv"

def create_sample_csv_file(row_count: int = 5000):
    """실습용 대용량 CSV 파일 생성"""
    with open(SAMPLE_CSV_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["tx_id", "customer_id", "price", "status"])
        for i in range(1, row_count + 1):
            writer.writerow([f"TX_{i:06d}", f"CUST_{i%100}", (i * 250) % 50000 + 1000, "COMPLETED" if i % 7 != 0 else "CANCELLED"])

def read_csv_chunks(file_path: str, chunk_size: int = 1000) -> Generator[List[Dict[str, str]], None, None]:
    """파일 전체를 메모리에 올리지 않고 청크 단위(예: 1000행씩)로 읽어 반환"""
    with open(file_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        chunk = []
        for row in reader:
            chunk.append(row)
            if len(chunk) == chunk_size:
                yield chunk
                chunk = []
        if chunk:
            yield chunk

def main():
    print("=" * 65)
    print("🚀 [Chunked Processing] 대용량 CSV 청크 스트리밍 실습")
    print("=" * 65)

    create_sample_csv_file(row_count=5000)
    print(f"📁 실습용 파일 생성 완료: {SAMPLE_CSV_PATH} (총 5,000행)")

    chunk_size = 1000
    total_processed = 0
    total_sales = 0

    print(f"\n⚙️ 청크 크기: {chunk_size}행씩 스트리밍 처리 시작...")
    for chunk_idx, chunk in enumerate(read_csv_chunks(SAMPLE_CSV_PATH, chunk_size=chunk_size), 1):
        # 청크 단위 비즈니스 로직 수행
        chunk_valid_sales = sum(int(row["price"]) for row in chunk if row["status"] == "COMPLETED")
        total_sales += chunk_valid_sales
        total_processed += len(chunk)
        print(f"  📦 [Chunk #{chunk_idx}] {len(chunk)}행 처리 완료 | 청크 매출: {chunk_valid_sales:,}원")

    print(f"\n📊 전체 처리 완료: 총 {total_processed:,}행 | 총 누적 매출: {total_sales:,}원")

    # 정리
    if os.path.exists(SAMPLE_CSV_PATH):
        os.remove(SAMPLE_CSV_PATH)

    print("\n🎉 Level 2 - 02 실습 완료!")

if __name__ == "__main__":
    main()
