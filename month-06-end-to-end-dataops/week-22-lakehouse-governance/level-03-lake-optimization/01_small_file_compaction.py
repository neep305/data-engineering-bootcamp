#!/usr/bin/env python3
"""
Week 22 - Level 3 - 실습 01: Delta Lake File Compaction (OPTIMIZE)
"""
def simulate_file_compaction():
    print("=" * 75)
    print("🚀 [File Compaction] 실시간 스트리밍 소형 파일 병합 (Small File Problem 해소)")
    print("=" * 75)

    num_small_files = 1000
    avg_size_kb = 128  # 128KB 파일 1000개 = 약 128MB
    print(f"📦 Compaction 전: {num_small_files:,}개 파일 (평균 크기: {avg_size_kb} KB)")
    print("  🚨 문제점: S3 GET 요청 오버헤드, 네임노드/드라이버 메타데이터 부하 극심")

    # OPTIMIZE 실행 시뮬레이션
    target_file_size_mb = 128
    num_compacted_files = (num_small_files * avg_size_kb) // (target_file_size_mb * 1024) or 1
    print(f"\n✨ [OPTIMIZE TABLE sales 실행 결과]:")
    print(f"  • {num_small_files}개 소형 파일 ➔ {num_compacted_files}개 대형 Parquet 파일(128MB)로 병합 완료")
    print("  • 메타데이터 로그에 이전 파일 'remove', 신규 대형 파일 'add' 원자적 기록")
    print("  ⚡ 쿼리 스캔 성능 5~20배 향상!")

def main():
    simulate_file_compaction()
    print("\n🎉 Level 3 - 01 실습 완료!")

if __name__ == "__main__":
    main()
