#!/usr/bin/env python3
"""
Week 07 - Level 1 - 실습 02: ShortCircuitOperator를 활용한 조건부 파이프라인 단축 평가(Skip)
"""
def check_new_data_available(new_file_count: int) -> bool:
    """새로운 데이터가 없으면 False를 반환하여 후속 모든 태스크를 스킵(Skip)"""
    print(f"🔍 [ShortCircuit] 신규 파일 수신 여부 검사: {new_file_count}건")
    if new_file_count > 0:
        print("  🟢 신규 데이터 존재 -> 후속 파이프라인 계속 진행")
        return True
    else:
        print("  🛑 신규 데이터 없음 -> 후속 모든 태스크를 즉시 SKIPPED 처리하고 종료!")
        return False

def main():
    print("=" * 70)
    print("🚀 [ShortCircuitOperator] 신규 데이터 유무에 따른 파이프라인 조기 차단")
    print("=" * 70)

    # 1. 데이터가 있는 경우
    print("\n--- [시나리오 1: 신규 데이터 5건] ---")
    should_proceed = check_new_data_available(5)
    print(f"후속 태스크 실행 여부: {should_proceed}")

    # 2. 데이터가 없는 경우
    print("\n--- [시나리오 2: 신규 데이터 0건] ---")
    should_proceed = check_new_data_available(0)
    print(f"후속 태스크 실행 여부: {should_proceed} (불필요한 클러스터 컴퓨팅 비용 절감)")

    print("\n🎉 Level 1 - 02 실습 완료!")

if __name__ == "__main__":
    main()
