#!/usr/bin/env python3
"""
Week 15 - Level 2 - 실습 01: Broadcast Hash Join (BHJ) 메커니즘과 네트워크 셔플 제거
"""
def explain_broadcast_hash_join(dim_table_mb: float = 8.0, fact_table_gb: float = 100.0):
    print("=" * 75)
    print(f"🚀 [Broadcast Hash Join] {dim_table_mb}MB 차원 테이블 + {fact_table_gb}GB 팩트 조인")
    print("=" * 75)

    threshold_mb = 10.0  # spark.sql.autoBroadcastJoinThreshold (기본 10MB)

    print(f"📌 차원 테이블 크기 : {dim_table_mb} MB (임계치 {threshold_mb}MB 이하)")
    print("1️⃣ [Driver Broadcast] 소형 차원 테이블을 드라이버가 읽어 전체 익스큐터에 브로드캐스트 복제")
    print("2️⃣ [Local Hash Lookup] 각 익스큐터는 자신의 로컬 팩트 파티션을 읽으며 메모리 해시 맵으로 즉시 조인")
    print("✨ [결과]: 대용량 팩트 테이블(100GB)에 대한 **네트워크 셔플(Shuffle Exchange) 완전 제거(0 bytes)**!")
    print("⚡ 실행 시간: Sort-Merge Join 대비 5~10배 단축")

def main():
    explain_broadcast_hash_join()
    print("\n🎉 Level 2 - 01 실습 완료!")

if __name__ == "__main__":
    main()
