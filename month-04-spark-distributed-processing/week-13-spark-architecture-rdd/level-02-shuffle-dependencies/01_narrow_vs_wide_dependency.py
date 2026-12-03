#!/usr/bin/env python3
"""
Week 13 - Level 2 - 실습 01: Narrow vs Wide Dependency와 Stage 분기 (실제 PySpark)

실제 RDD 계보(lineage)를 toDebugString()으로 출력하여, map/filter 같은 Narrow 연산은
셔플 없이 하나의 Stage로 파이프라이닝되고, reduceByKey 같은 Wide 연산은 ShuffledRDD를
만들며 Stage 경계를 생성함을 직접 확인합니다.
"""
from pyspark.sql import SparkSession


def build_spark(app_name: str) -> SparkSession:
    spark = (
        SparkSession.builder
        .master("local[*]")
        .appName(app_name)
        .config("spark.ui.enabled", "false")
        .config("spark.sql.shuffle.partitions", "8")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")
    return spark


def main():
    print("=" * 75)
    print("🚀 [Spark Execution DAG] 실제 RDD 계보로 보는 Narrow vs Wide Dependency")
    print("=" * 75)

    spark = build_spark("week13-l2-dependency")
    sc = spark.sparkContext

    base = sc.parallelize(range(1, 21), numSlices=4)

    # 🟢 Narrow Dependency: map → filter (셔플 없음, 단일 Stage)
    narrow_rdd = base.map(lambda x: (x % 5, x)).filter(lambda kv: kv[1] > 2)
    narrow_dbg = narrow_rdd.toDebugString().decode()
    print("🟢 [1] Narrow Dependency (map → filter):")
    print(narrow_dbg)
    narrow_shuffles = narrow_dbg.count("ShuffledRDD")
    print(f"  • 특징: 부모 파티션 → 자식 파티션 1:1 매핑, 네트워크 셔플 없이 Pipelining")
    print(f"  • ShuffledRDD 개수: {narrow_shuffles} (셔플 경계 없음 = 단일 Stage)\n")

    # 🔴 Wide Dependency: reduceByKey (셔플 발생, Stage 분기)
    wide_rdd = narrow_rdd.reduceByKey(lambda a, b: a + b)
    wide_dbg = wide_rdd.toDebugString().decode()
    print("🔴 [2] Wide Dependency (+ reduceByKey):")
    print(wide_dbg)
    wide_shuffles = wide_dbg.count("ShuffledRDD")
    print(f"  • 특징: 부모 파티션 데이터가 여러 자식 파티션으로 재분배(Shuffle)")
    print(f"  • ShuffledRDD 개수: {wide_shuffles} (셔플 경계 = 새로운 Stage 생성)")

    # 실제 결과 및 계보 구조 검증
    result = dict(wide_rdd.collect())
    assert narrow_shuffles == 0, "Narrow 체인에 셔플이 감지되면 안 됩니다"
    assert wide_shuffles >= 1, "Wide 연산(reduceByKey)은 셔플을 유발해야 합니다"
    assert result[0] == sum(x for x in range(1, 21) if x % 5 == 0 and x > 2)
    print("\n✅ [Assert] Narrow=셔플0 / Wide=셔플1 이상, 집계 결과까지 검증 완료.")

    print("\n🎉 Level 2 - 01 실습 완료!")


if __name__ == "__main__":
    main()
