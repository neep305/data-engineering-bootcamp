#!/usr/bin/env python3
"""
Week 15 - Level 1 - 실습 01: Spark 데이터 스큐(Data Skew / Straggler Task) 감지기
"""
import statistics

def detect_partition_data_skew(partition_row_counts: list):
    print("=" * 75)
    print("🚀 [Data Skew Detector] 파티션별 레코드 편중 및 지연 태스크(Straggler) 진단")
    print("=" * 75)

    total_rows = sum(partition_row_counts)
    mean_rows = statistics.mean(partition_row_counts)
    stdev_rows = statistics.stdev(partition_row_counts)
    max_rows = max(partition_row_counts)
    max_idx = partition_row_counts.index(max_rows)

    skew_ratio = max_rows / mean_rows if mean_rows > 0 else 1.0

    print(f"📦 총 파티션 수: {len(partition_row_counts)}개 | 총 데이터 행: {total_rows:,}건")
    print(f"📊 파티션별 평균: {mean_rows:,.0f}건 | 표준편차: {stdev_rows:,.0f}건")
    print(f"🔥 최대 파티션: Partition #{max_idx} ({max_rows:,}건, 평균의 {skew_ratio:.1f}배)")

    if skew_ratio >= 3.0:
        print("\n🚨 [CRITICAL SKEW] 심각한 데이터 쏠림 감지! 1개 익스큐터만 끝나지 않는 Straggler 현상 및 OOM 위험!")
        print("  👉 조치: Salt Key(소금치기) 기법 또는 AQE Skew Join 활성화 필요")
    else:
        print("\n🟢 [HEALTHY] 데이터가 클러스터 파티션들에 균등하게 분산되어 있습니다.")

def main():
    # 5개 파티션 중 1개에 데이터 90% 몰림 (Null 값 또는 특정 슈퍼 유저 ID)
    skewed_partitions = [5000, 4800, 5200, 4900, 180000]
    detect_partition_data_skew(skewed_partitions)
    print("\n🎉 Level 1 - 01 실습 완료!")

if __name__ == "__main__":
    main()
