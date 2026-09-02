#!/usr/bin/env python3
"""
Week 15 - Level 3 - 실습 02: Spark Bucketing (bucketBy)을 통한 사전 셔플 방지 설계
"""
def explain_spark_bucketing():
    print("=" * 75)
    print("🚀 [Spark Bucketing] `df.write.bucketBy(50, 'user_id').saveAsTable('users')`")
    print("=" * 75)

    spec = """
    df.write \\
      .mode('overwrite') \\
      .bucketBy(50, 'user_id') \\
      .sortBy('event_timestamp') \\
      .saveAsTable('bucketed_events')
    """
    print(spec)
    print("-" * 75)
    print("✨ Bucketing의 장점:")
    print("  1. 고정된 N개(50개)의 버킷 파일로 물리 디스크에 해시 분할 저장")
    print("  2. 향후 동일하게 50 버킷된 테이블과 조인 시 **Sort-Merge Join의 셔플(Exchange)이 100% 생략**됨")
    print("  3. 특정 user_id에 대한 점 쿼리(Point Query) 시 50개 중 1개 버킷만 스캔하여 DW 수준의 속도 제공")

def main():
    explain_spark_bucketing()
    print("\n🎉 Level 3 - 02 실습 완료!")

if __name__ == "__main__":
    main()
