#!/usr/bin/env python3
"""
Week 19 - Level 3 - 실습 02: Spark State Store 최적화 (HDFSBacked vs RocksDB)
"""
def compare_state_store_providers():
    print("=" * 75)
    print("🚀 [Spark State Store Tuning] 대용량 상태(Stateful Streaming) 관리 엔진")
    print("=" * 75)

    providers = [
        ("1. HDFSBackedStateStoreProvider (기본)", "JVM 힙 메모리에 상태를 유지하고 체크포인트에 비동기 백업. (상태가 수 GB를 넘으면 심각한 JVM GC Pause 및 OOM 유발)"),
        ("2. RocksDBStateStoreProvider (엔터프라이즈 권장)", "C++ 기반 임베디드 KV 엔진인 RocksDB를 활용하여 Off-Heap 디스크 기반으로 상태 저장. 수백만 개의 키 상태를 JVM 힙 부담 0%로 안정적 관리!")
    ]

    for name, desc in providers:
        print(f"📦 {name}")
        print(f"   {desc}\n")

    print("🔧 활성화 설정:")
    print("   spark.sql.streaming.stateStore.providerClass = org.apache.spark.sql.execution.streaming.state.RocksDBStateStoreProvider")

def main():
    compare_state_store_providers()
    print("🎉 Level 3 - 02 실습 완료!")

if __name__ == "__main__":
    main()
