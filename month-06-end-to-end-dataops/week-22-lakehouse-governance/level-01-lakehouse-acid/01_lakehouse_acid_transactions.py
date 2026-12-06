#!/usr/bin/env python3
"""
Week 22 - Level 1 - 실습 01: Lakehouse ACID 트랜잭션 및 낙관적 동시성 제어(OCC) — 실제 Delta Lake

학습 포인트
  1) Atomicity: 쓰기 작업이 도중에 실패하면 _delta_log 에 커밋이 기록되지 않으므로,
     디스크에 Parquet 파일이 일부 남아 있어도 독자(reader)에게는 '보이지 않는다'.
  2) OCC(Optimistic Concurrency Control): 두 Job 이 같은 스냅샷(v1)을 읽고 같은 파일을 수정하면,
     먼저 커밋한 쪽이 이기고 늦은 쪽은 ConcurrentModificationException 계열 예외로 커밋이 거부된다.
     늦은 쪽은 '최신 스냅샷을 다시 읽고 재시도'해야 한다.

충돌을 매번 재현하기 위해, Job A 의 UPDATE 스캔 단계에 '파일 기반 배리어(barrier)' UDF 를 넣어
Job A 가 v1 스냅샷을 읽은 뒤 잠시 멈춘 사이 Job B 가 먼저 커밋하도록 만듭니다.
"""
import os
import sys
import threading
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lakehouse_common import (  # noqa: E402
    LAKEHOUSE_ROOT, banner, commit_versions, fresh_table_path, get_spark, parquet_files_on_disk, active_files,
)

TABLE = "delta_customer_silver"


def demo_atomic_commit(spark, path):
    from pyspark.sql import functions as F
    from pyspark.sql.functions import udf
    from pyspark.sql.types import IntegerType

    print("\n--- [1] 원자적 커밋(Atomicity): 실패한 쓰기는 테이블에 흔적을 남기지 않는다 ---")
    spark.createDataFrame([(1, "Alice", 100.0), (2, "Bob", 200.0)], "id INT, name STRING, amount DOUBLE") \
        .write.format("delta").save(path)
    print(f"✅ v0 생성: {spark.read.format('delta').load(path).count()}건 | 커밋 버전: {commit_versions(path)}")

    @udf(IntegerType())
    def fail_on_poison(i):
        if i == 9999:
            raise ValueError("💥 파티션 처리 중 장애 발생 (poison record)")
        return i

    # 4개 파티션 중 마지막 파티션만 실패 → 앞의 파티션들은 Parquet 파일을 이미 써둔 상태
    bad_batch = spark.range(0, 400).withColumn("id", F.when(F.col("id") == 399, F.lit(9999)).otherwise(F.col("id"))) \
        .repartition(4).sortWithinPartitions("id") \
        .select(fail_on_poison(F.col("id").cast("int")).alias("id"),
                F.concat(F.lit("user_"), F.col("id")).alias("name"),
                F.lit(1.0).alias("amount"))
    files_before = parquet_files_on_disk(path)
    spark.sparkContext.setLogLevel("FATAL")  # 의도된 실패이므로 Executor 스택트레이스 출력 억제
    try:
        bad_batch.write.format("delta").mode("append").save(path)
        raise AssertionError("실패해야 하는 쓰기가 성공했습니다")
    except Exception as e:  # Py4JJavaError / PythonException
        print(f"🚨 Append Job 실패: {type(e).__name__} (poison record)")
    finally:
        spark.sparkContext.setLogLevel("ERROR")

    count_after = spark.read.format("delta").load(path).count()
    orphans = sorted(set(parquet_files_on_disk(path)) - set(files_before))
    print(f"📌 커밋 버전: {commit_versions(path)} (v1 커밋 없음) | 독자가 보는 건수: {count_after}건")
    print(f"🗑️  디스크에 남은 '고아(orphan)' Parquet 파일: {len(orphans)}개 → 로그에 add 되지 않아 읽히지 않음 (VACUUM 대상)")
    assert commit_versions(path) == [0], "실패한 쓰기가 커밋되어서는 안 됩니다"
    assert count_after == 2, "실패한 쓰기의 일부 행이 보이면 안 됩니다"
    assert not (set(orphans) & set(active_files(path))), "고아 파일은 활성 파일 목록에 없어야 합니다"


def run_with_retry(job_name, fn, max_attempts=5, backoff_sec=0.5):
    """
    OCC 충돌 시 '최신 스냅샷을 다시 읽고' 재시도하는 루프.
    🛠️ [Level 1 과제] 고정 대기(backoff_sec)를 지수 백오프 + 지터(jitter)로 바꿔 보세요.
    """
    from delta import exceptions as dx

    # delta-spark 가 JVM 의 ConcurrentModificationException 계열을 변환한 Python 예외들
    occ_errors = (dx.DeltaConcurrentModificationException, dx.ConcurrentWriteException,
                  dx.MetadataChangedException, dx.ProtocolChangedException, dx.ConcurrentAppendException,
                  dx.ConcurrentDeleteReadException, dx.ConcurrentDeleteDeleteException,
                  dx.ConcurrentTransactionException)

    for attempt in range(1, max_attempts + 1):
        try:
            fn()
            print(f"✅ [{job_name}] 커밋 성공 (시도 {attempt}회차)")
            return attempt
        except occ_errors as e:
            print(f"🚨 [{job_name}] OCC 충돌 ({type(e).__name__}) → 최신 버전 기준으로 재시도 ({attempt}/{max_attempts})")
            time.sleep(backoff_sec)
    raise RuntimeError(f"{job_name}: 최대 재시도 횟수 초과")


def demo_occ_conflict(spark, path):
    from delta.tables import DeltaTable
    from pyspark.sql import functions as F
    from pyspark.sql.functions import udf
    from pyspark.sql.types import BooleanType

    print("\n--- [2] 낙관적 동시성 제어(OCC): 같은 파일을 동시에 수정하면 늦게 커밋한 쪽이 거부된다 ---")
    spark.createDataFrame([(3, "Charlie", 300.0)], "id INT, name STRING, amount DOUBLE") \
        .write.format("delta").mode("append").save(path)
    print(f"✅ v1 커밋: Charlie 추가 | 현재 버전: {max(commit_versions(path))}")

    barrier_dir = os.path.join(LAKEHOUSE_ROOT, "_occ_barrier")
    os.makedirs(barrier_dir, exist_ok=True)
    started, release = os.path.join(barrier_dir, "started"), os.path.join(barrier_dir, "release")
    for f in (started, release):
        if os.path.exists(f):
            os.remove(f)

    @udf(BooleanType())
    def wait_for_release(_id):
        # Python 워커 프로세스에서 실행 → 파일로 드라이버와 신호를 주고받는다
        open(started, "a").close()
        deadline = time.time() + 60
        while not os.path.exists(release) and time.time() < deadline:
            time.sleep(0.1)
        return True

    attempts, errors = {}, []

    def job_a():
        # Job A: 모든 고객 등급을 'GOLD' 로 변경하는 UPDATE (v1 스냅샷 기준으로 스캔하다 배리어에서 대기)
        def update():
            df = DeltaTable.forPath(spark, path)
            df.update(condition=wait_for_release(F.col("id")), set={"name": F.concat(F.col("name"), F.lit("_GOLD"))})
        try:
            attempts["A"] = run_with_retry("Job A: UPDATE", update)
        except Exception as e:  # 스레드 예외를 메인 스레드로 전달
            errors.append(e)

    t = threading.Thread(target=job_a)
    t.start()
    while not os.path.exists(started):  # Job A 가 v1 스냅샷을 읽고 스캔을 시작할 때까지 대기
        if not t.is_alive():
            raise RuntimeError(f"Job A 가 배리어 도달 전에 종료되었습니다: {errors}")
        time.sleep(0.1)

    # Job B: Job A 가 멈춘 사이 같은 파일을 건드리는 DELETE 를 먼저 커밋
    DeltaTable.forPath(spark, path).delete("name = 'Alice'")
    print(f"✅ [Job B: DELETE] 먼저 커밋 성공 → 현재 버전 v{max(commit_versions(path))}")
    open(release, "a").close()  # Job A 재개 → 커밋 시점에 충돌 감지
    t.join()
    if errors:
        raise errors[0]

    rows = sorted((r.id, r.name) for r in spark.read.format("delta").load(path).collect())
    print(f"📊 최종 데이터: {rows}")
    spark.sql(f"DESCRIBE HISTORY delta.`{path}`").select("version", "operation", "readVersion").show(truncate=False)
    assert attempts["A"] >= 2, "Job A 는 첫 시도에서 OCC 충돌이 나야 합니다"
    assert all(name.endswith("_GOLD") for _, name in rows) and [i for i, _ in rows] == [2, 3], \
        "재시도한 UPDATE 는 Job B 의 DELETE 결과(최신 스냅샷) 위에 적용되어야 합니다"


def main():
    banner(f"🚀 [Lakehouse ACID & OCC] 실제 Delta Lake 원자적 커밋 및 낙관적 동시성 제어 ({TABLE})")
    spark = get_spark()
    path = fresh_table_path(TABLE)
    demo_atomic_commit(spark, path)
    demo_occ_conflict(spark, path)
    print("\n🎉 Level 1 - 01 실습 완료!")


if __name__ == "__main__":
    main()
