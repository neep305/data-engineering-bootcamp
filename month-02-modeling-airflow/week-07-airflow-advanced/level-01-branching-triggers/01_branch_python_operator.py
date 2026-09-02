#!/usr/bin/env python3
"""
Week 07 - Level 1 - 실습 01: BranchPythonOperator를 활용한 동적 실행 분기
"""
import random

def determine_data_source():
    """조건에 따라 실행할 하위 태스크의 task_id를 반환"""
    sources = ["fetch_from_api", "fetch_from_s3", "fetch_from_sftp"]
    chosen = random.choice(sources)
    print(f"🔀 [Branch Decision] 조건 판별 결과 -> '{chosen}' 태스크로 분기합니다.")
    return chosen

def main():
    print("=" * 70)
    print("🚀 [BranchPythonOperator] 런타임 조건에 따른 태스크 경로 분기")
    print("=" * 70)

    selected_task = determine_data_source()
    print(f"✅ 선택된 태스크 '{selected_task}'만 실행되고 나머지 경로는 'SKIPPED' 상태로 처리됩니다.")
    print("🎉 Level 1 - 01 실습 완료!")

if __name__ == "__main__":
    main()
