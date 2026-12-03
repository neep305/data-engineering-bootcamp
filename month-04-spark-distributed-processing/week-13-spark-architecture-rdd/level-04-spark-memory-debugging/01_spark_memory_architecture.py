#!/usr/bin/env python3
"""
Week 13 - Level 4 - 실습 01: Unified Memory Manager 실측 (실제 PySpark)

실제 SparkSession 빌더로 executor/driver 메모리 및 memory.fraction 을 설정하고,
spark.conf.get() 으로 실제 적용된 값을 되읽어 Execution/Storage/User 메모리 구획을
계산합니다.
"""
from pyspark.sql import SparkSession


def build_spark(app_name: str) -> SparkSession:
    spark = (
        SparkSession.builder
        .master("local[*]")
        .appName(app_name)
        .config("spark.ui.enabled", "false")
        .config("spark.driver.memory", "2g")
        .config("spark.executor.memory", "8g")
        .config("spark.memory.fraction", "0.6")
        .config("spark.memory.storageFraction", "0.5")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")
    return spark


def parse_mem_gb(value: str) -> float:
    value = value.strip().lower()
    if value.endswith("g"):
        return float(value[:-1])
    if value.endswith("m"):
        return float(value[:-1]) / 1024
    return float(value) / (1024 ** 3)


def main():
    print("=" * 75)
    print("🚀 [Spark Unified Memory Model] 실제 설정값 기반 Executor 메모리 구조")
    print("=" * 75)

    spark = build_spark("week13-l4-memory")

    # 실제 적용된 설정값을 되읽는다
    exec_mem = spark.conf.get("spark.executor.memory")
    mem_fraction = float(spark.conf.get("spark.memory.fraction"))
    storage_fraction = float(spark.conf.get("spark.memory.storageFraction"))
    exec_gb = parse_mem_gb(exec_mem)

    print(f"⚙️ [실제 적용된 설정 (spark.conf.get)]")
    print(f"  • spark.executor.memory        = {exec_mem} ({exec_gb} GB)")
    print(f"  • spark.memory.fraction        = {mem_fraction}")
    print(f"  • spark.memory.storageFraction = {storage_fraction}\n")

    reserved_mb = 300  # Spark 내부 예약 메모리
    usable_mb = exec_gb * 1024 - reserved_mb
    unified = usable_mb * mem_fraction
    user_mem = usable_mb * (1 - mem_fraction)
    storage_mem = unified * storage_fraction
    execution_mem = unified * (1 - storage_fraction)

    print(f"📦 [1] Usable Memory (예약 {reserved_mb}MB 제외): {usable_mb:,.0f} MB")
    print(f"  ├─ ⚙️ Spark Memory ({mem_fraction*100:.0f}%): {unified:,.0f} MB")
    print(f"  │    ├─ ⚡ Execution Memory (Shuffle/Join/Sort): {execution_mem:,.0f} MB")
    print(f"  │    └─ 💾 Storage Memory   (Cache/Broadcast)  : {storage_mem:,.0f} MB")
    print(f"  └─ 👤 User Memory ({(1-mem_fraction)*100:.0f}% - UDF/사용자 객체): {user_mem:,.0f} MB")
    print("💡 Unified Memory Manager: Execution/Storage는 경계를 넘나들며 동적으로 빌려 씁니다.")

    # 검증: 되읽은 설정이 우리가 세팅한 값과 일치
    assert exec_gb == 8.0, f"executor.memory 되읽기 실패: {exec_mem}"
    assert abs(mem_fraction - 0.6) < 1e-9, "memory.fraction 불일치"
    assert abs((execution_mem + storage_mem) - unified) < 1e-6, "구획 합계 불일치"
    print("\n✅ [Assert] 실제 적용된 메모리 설정값과 구획 계산 검증 완료.")

    print("\n🎉 Level 4 - 01 실습 완료!")


if __name__ == "__main__":
    main()
