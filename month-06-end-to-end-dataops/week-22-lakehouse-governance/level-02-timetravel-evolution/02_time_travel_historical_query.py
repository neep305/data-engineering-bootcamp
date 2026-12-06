#!/usr/bin/env python3
"""
Week 22 - Level 2 - 실습 02: Lakehouse Time Travel, RESTORE, 그리고 VACUUM 의 함정 — 실제 Delta Lake

학습 포인트
  1) VERSION AS OF / timestampAsOf 로 과거 스냅샷을 그대로 조회한다.
  2) 잘못된 대량 UPDATE 를 RESTORE TABLE ... TO VERSION AS OF 로 즉시 되돌린다 (RESTORE 도 새 커밋이다).
  3) VACUUM 은 더 이상 참조되지 않는 파일을 물리 삭제한다 → 삭제된 파일이 필요한 과거 버전은 조회 불가.
     (이 실습은 데모를 위해 보존 기간 검사를 끄고 RETAIN 0 HOURS 를 사용합니다. 운영에서는 금지!)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lakehouse_common import banner, fresh_table_path, get_spark, parquet_files_on_disk  # noqa: E402

TABLE = "delta_customer_silver_tt"


def total(spark, sql):
    return spark.sql(sql).collect()[0][0]


def main():
    banner("🚀 [Lakehouse Time Travel] 스냅샷 기반 과거 데이터 조회, RESTORE, VACUUM")
    spark = get_spark()
    path = fresh_table_path(TABLE)
    t = f"delta.`{path}`"

    spark.createDataFrame([(1, "Alice", 100.0), (2, "Bob", 200.0), (3, "Cara", 300.0)],
                          "id INT, name STRING, amount DOUBLE").write.format("delta").save(path)
    v0_ts = spark.sql(f"DESCRIBE HISTORY {t}").filter("version = 0").collect()[0]["timestamp"]
    print(f"✅ v0 적재: 총 금액 {total(spark, f'SELECT SUM(amount) FROM {t}')}")

    # 실수로 WHERE 절 없는 대량 UPDATE 실행!
    spark.sql(f"UPDATE {t} SET amount = 0")
    print(f"💥 v1 잘못된 UPDATE 실행 후 총 금액: {total(spark, f'SELECT SUM(amount) FROM {t}')}")

    # 1) 타임 트래블 조회 (SQL + DataFrame API)
    v0_sum = total(spark, f"SELECT SUM(amount) FROM {t} VERSION AS OF 0")
    ts_sum = spark.read.format("delta").option("timestampAsOf", str(v0_ts)).load(path).agg({"amount": "sum"}).collect()[0][0]
    print(f"\n⏪ SELECT ... VERSION AS OF 0 → 총 금액 {v0_sum}")
    print(f"⏪ .option('timestampAsOf', '{v0_ts}') → 총 금액 {ts_sum}")

    # 2) RESTORE
    spark.sql(f"RESTORE TABLE {t} TO VERSION AS OF 0").show(truncate=False)
    restored_sum = total(spark, f"SELECT SUM(amount) FROM {t}")
    print(f"♻️  RESTORE 후 총 금액: {restored_sum} (데이터 복사 없이 v0 파일을 다시 add 하는 커밋)")
    spark.sql(f"DESCRIBE HISTORY {t}").select("version", "operation").orderBy("version").show()

    # 3) VACUUM: v1 에서 쓴 파일(amount=0)은 이제 어떤 버전에서도 '현재'가 아님 → 물리 삭제
    files_before = len(parquet_files_on_disk(path))
    spark.sql(f"VACUUM {t} RETAIN 0 HOURS")
    files_after = len(parquet_files_on_disk(path))
    print(f"🧹 VACUUM RETAIN 0 HOURS: Parquet 파일 {files_before}개 → {files_after}개")
    spark.sparkContext.setLogLevel("FATAL")  # 의도된 실패이므로 Executor 로그 억제
    try:
        spark.sql(f"SELECT SUM(amount) FROM {t} VERSION AS OF 1").collect()
        v1_readable = True
    except Exception as e:
        v1_readable = False
        print(f"🚨 VERSION AS OF 1 조회 실패: {type(e).__name__} — 필요한 Parquet 파일이 VACUUM 으로 삭제됨")
    finally:
        spark.sparkContext.setLogLevel("ERROR")
    print("  👉 VACUUM 보존 기간(기본 7일)은 '타임 트래블 가능 기간'이자 '실행 중인 긴 쿼리 보호 기간'이다.")

    # 자가 검증
    assert v0_sum == ts_sum == restored_sum == 600.0
    assert files_after < files_before and not v1_readable
    print("\n🎉 Level 2 - 02 실습 완료!")


if __name__ == "__main__":
    main()
