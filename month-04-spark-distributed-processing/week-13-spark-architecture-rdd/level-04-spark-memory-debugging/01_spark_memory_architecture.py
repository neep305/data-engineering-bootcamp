#!/usr/bin/env python3
"""
Week 13 - Level 4 - 실습 01: Spark Executor 메모리 아키텍처 (Unified Memory Management)
"""
def explain_spark_memory_model(executor_memory_gb: float = 8.0):
    print("=" * 75)
    print(f"🚀 [Spark Unified Memory Model] {executor_memory_gb} GB Executor 메모리 구조")
    print("=" * 75)

    reserved_mb = 300  # Spark 내부 시스템 예약 메모리 (300MB)
    usable_mb = (executor_memory_gb * 1024) - reserved_mb
    
    # spark.memory.fraction (기본 0.6)
    unified_spark_memory = usable_mb * 0.6
    user_memory = usable_mb * 0.4
    
    # spark.memory.storageFraction (기본 0.5)
    storage_memory_min = unified_spark_memory * 0.5  # Cache/Persist 및 Broadcast 전용
    execution_memory_min = unified_spark_memory * 0.5 # Shuffle, Join, Aggregation 버퍼

    print(f"📦 [1] Usable Memory (전체 가용)     : {usable_mb:,.0f} MB")
    print(f"  ├─ ⚙️ Spark Memory (60%): {unified_spark_memory:,.0f} MB")
    print(f"  │    ├─ ⚡ Execution Memory (연산 버퍼): {execution_memory_min:,.0f} MB")
    print(f"  │    └─ 💾 Storage Memory   (캐시/브로드캐스트): {storage_memory_min:,.0f} MB")
    print(f"  └─ 👤 User Memory  (40% - 사용자 객체/UDF): {user_memory:,.0f} MB")
    print(f"🛡️ [2] Off-Heap / Memory Overhead (10%): {executor_memory_gb * 1024 * 0.1:,.0f} MB (PySpark C/Python 통신용)")

def main():
    explain_spark_memory_model(8.0)
    print("\n🎉 Level 4 - 01 실습 완료!")

if __name__ == "__main__":
    main()
