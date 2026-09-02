#!/usr/bin/env python3
"""
Week 13 - Level 4 - 실습 02: Spark OOM(Out of Memory) 원인 판별 및 디버깅 가이드
"""
def diagnose_spark_oom(error_log: str):
    print("=" * 75)
    print("🩺 [Spark OOM Diagnoser] 장애 로그 분석 및 처방")
    print("=" * 75)

    if "java.lang.OutOfMemoryError: Java heap space" in error_log:
        if "at org.apache.spark.util.collection.ExternalAppendOnlyMap" in error_log:
            print("🚨 [Executor OOM] 원인: 특정 파티션에 과도한 데이터가 몰리는 '데이터 스큐(Data Skew)' 또는 셔플 파티션 부족!")
            print("  👉 해결책: 1) Salting 기법 적용, 2) spark.sql.shuffle.partitions 증가, 3) spark.executor.memory 상향")
        elif "at org.apache.spark.storage.BlockManager" in error_log:
            print("🚨 [Executor OOM] 원인: 무분별한 df.cache()로 인한 Storage Memory 고갈!")
            print("  👉 해결책: 사용 완료된 DataFrame에 df.unpersist() 명시적 호출")
    elif "Container killed by YARN/K8s for exceeding memory limits" in error_log:
        print("🚨 [Off-Heap / Overhead OOM] 원인: PySpark Python 프로세스 메모리 또는 JVM Overhead 초과!")
        print("  👉 해결책: spark.executor.memoryOverhead (기본 10%) 값을 20%~30%로 상향 설정")
    elif "Total size of serialized results of ... is bigger than spark.driver.maxResultSize" in error_log:
        print("🚨 [Driver OOM] 원인: 대용량 데이터셋에 대해 df.collect() 또는 toPandas() 호출!")
        print("  👉 해결책: 드라이버로 전체 데이터를 가져오지 말고 df.write.parquet()로 분산 저장하거나 df.take(100) 사용")
    else:
        print("❓ 미확인 메모리 에러")

def main():
    sample_errors = [
        "java.lang.OutOfMemoryError: Java heap space\n at org.apache.spark.util.collection.ExternalAppendOnlyMap.insertAll",
        "Container killed by YARN/K8s for exceeding memory limits. 4.2 GB of 4.0 GB used.",
        "Total size of serialized results of 16 tasks (1048.5 MiB) is bigger than spark.driver.maxResultSize (1024.0 MiB)"
    ]

    for err in sample_errors:
        print(f"\n[입력 로그]:\n{err.strip()}")
        diagnose_spark_oom(err)
        print("-" * 75)

    print("🎉 Level 4 - 02 실습 완료!")

if __name__ == "__main__":
    main()
