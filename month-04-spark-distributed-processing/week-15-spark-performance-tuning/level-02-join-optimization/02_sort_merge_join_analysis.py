#!/usr/bin/env python3
"""
Week 15 - Level 2 - 실습 02: Sort-Merge Join (SMJ) 3단계 프로세스 및 셔플 오버헤드
"""
def explain_sort_merge_join():
    print("=" * 75)
    print("🚀 [Sort-Merge Join] 대용량 테이블 간(100GB vs 50GB) 조인의 3단계")
    print("=" * 75)

    stages = [
        ("1. Shuffle Phase (Exchange)", "양쪽 테이블의 데이터를 조인 키의 해시값 기준으로 200개 파티션으로 네트워크 재분배"),
        ("2. Sort Phase (Sort)", "각 파티션 내부에서 조인 키를 기준으로 로컬 정렬 수행 (Spill to disk 위험)"),
        ("3. Merge Phase (Merge)", "정렬된 양쪽 스트림을 순차 스캔하면서 일치하는 키를 병합 매칭")
    ]

    for step, desc in stages:
        print(f"⚙️ {step:<30} ➔ {desc}")

    print("\n💡 엔터프라이즈 최적화 팁:")
    print("   자주 조인되는 대용량 테이블들은 사전에 `bucketBy(200, 'join_key')`로 버케팅 저장해두면")
    print("   1단계 셔플과 2단계 정렬을 생략하고 3단계 Merge만 즉시 수행(Bucket-Join)할 수 있습니다.")

def main():
    explain_sort_merge_join()
    print("\n🎉 Level 2 - 02 실습 완료!")

if __name__ == "__main__":
    main()
