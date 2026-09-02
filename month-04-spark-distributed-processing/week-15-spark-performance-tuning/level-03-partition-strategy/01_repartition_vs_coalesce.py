#!/usr/bin/env python3
"""
Week 15 - Level 3 - 실습 01: repartition() vs coalesce() 차이점 및 파티션 축소 최적화
"""
def compare_repartition_and_coalesce(initial_parts: int = 1000, target_parts: int = 10):
    print("=" * 75)
    print(f"🚀 [Partition Strategy] {initial_parts}개 ➔ {target_parts}개로 파티션 축소 시 비교")
    print("=" * 75)

    print("🔴 [1] df.repartition(10):")
    print("  • 동작: 전체 파티션에 대해 해시 기반 Full Network Shuffle을 발생시킴.")
    print("  • 용도: 파티션 수를 늘릴 때(10 ➔ 1000) 또는 균등한 크기로 완전히 재분배할 때 필수.")
    print("  • 비용: 대량 네트워크 I/O 및 Stage 생성.")

    print("\n🟢 [2] df.coalesce(10):")
    print("  • 동작: 네트워크 셔플 없이 인접한 파티션들을 메모리 상에서 단순히 병합(Merge).")
    print("  • 용도: 필터링 후 줄어든 데이터셋을 디스크/S3에 소형 파일(Small Files) 없이 저장할 때 최적.")
    print("  • 비용: 셔플 없음(0 bytes Network I/O) ➔ 처리 속도 10배 이상 빠름!")

def main():
    compare_repartition_and_coalesce()
    print("\n🎉 Level 3 - 01 실습 완료!")

if __name__ == "__main__":
    main()
