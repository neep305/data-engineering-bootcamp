#!/usr/bin/env python3
"""
Week 19 - Level 1 - 실습 02: Structured Streaming 3대 출력 모드 (Output Modes)
"""
def explain_output_modes():
    print("=" * 75)
    print("🚀 [Streaming Output Modes] Append vs Complete vs Update 비교")
    print("=" * 75)

    modes = [
        ("1. Append Mode (기본)", "새로 추가된 결과 행만 싱크에 출력 (집계 쿼리에서는 워터마크가 지나 확정된 행만 출력)"),
        ("2. Complete Mode", "매 마이크로 배치마다 전체 집계 결과 테이블 전체를 싱크에 덮어씀 (대시보드/메모리 싱크 전용)"),
        ("3. Update Mode", "이전 배치 대비 변경되거나 새로 추가된 행만 선택적으로 싱크에 업데이트 (RDBMS UPSERT 연동에 최적)")
    ]

    for m, desc in modes:
        print(f"✨ {m:<25} ➔ {desc}")

def main():
    explain_output_modes()
    print("\n🎉 Level 1 - 02 실습 완료!")

if __name__ == "__main__":
    main()
