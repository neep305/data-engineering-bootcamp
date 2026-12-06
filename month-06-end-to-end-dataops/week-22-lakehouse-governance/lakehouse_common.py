#!/usr/bin/env python3
"""
Week 22 공용 헬퍼: 실제 Delta Lake(delta-spark) SparkSession 생성 및 _delta_log 분석 유틸리티

- 모든 Level 1~3 실습은 이 모듈의 get_spark()로 `local[*]` Spark + Delta Lake 세션을 만듭니다.
- 테이블은 일회용(disposable) 디렉터리 WEEK22_LAKEHOUSE_DIR (기본값: /tmp/week22_lakehouse) 아래에 생성되며,
  각 실습은 시작할 때 자신의 하위 디렉터리만 삭제 후 재생성합니다.
"""
import glob
import json
import os
import shutil
import sys

LAKEHOUSE_ROOT = os.environ.get("WEEK22_LAKEHOUSE_DIR", "/tmp/week22_lakehouse")

_spark = None


def get_spark(app_name: str = "week22-lakehouse"):
    """delta-spark가 설치된 PySpark 세션을 생성(또는 재사용)합니다."""
    global _spark
    if _spark is not None:
        return _spark

    try:
        from delta import configure_spark_with_delta_pip
        from pyspark.sql import SparkSession
    except ImportError:
        print("❌ pyspark / delta-spark 가 설치되어 있지 않습니다.")
        print("   👉 week-22 디렉터리에서: pip install -r requirements.txt  (README '실행 환경 설정' 참고)")
        sys.exit(1)

    # 드라이버와 Python 워커가 같은 인터프리터(venv)를 쓰도록 고정 (PYTHON_VERSION_MISMATCH 방지)
    os.environ.setdefault("PYSPARK_PYTHON", sys.executable)
    os.environ.setdefault("PYSPARK_DRIVER_PYTHON", sys.executable)

    builder = (
        SparkSession.builder.master("local[*]")
        .appName(app_name)
        .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
        .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog")
        .config("spark.sql.shuffle.partitions", "4")
        .config("spark.ui.enabled", "false")
        .config("spark.ui.showConsoleProgress", "false")
        # 실습용: 짧은 보존 기간의 VACUUM 데모를 허용 (운영 환경에서는 절대 끄지 마세요!)
        .config("spark.databricks.delta.retentionDurationCheck.enabled", "false")
        .config("spark.sql.warehouse.dir", os.path.join(LAKEHOUSE_ROOT, "spark-warehouse"))
    )
    # configure_spark_with_delta_pip: pip로 설치한 delta-spark 버전에 맞는 delta-spark_2.12 JAR를
    # spark.jars.packages 로 지정합니다. (최초 1회 Maven Central에서 ~/.ivy2 로 다운로드)
    _spark = configure_spark_with_delta_pip(builder).getOrCreate()
    _spark.sparkContext.setLogLevel("ERROR")
    return _spark


def fresh_table_path(name: str) -> str:
    """실습 전용 테이블 경로를 비우고 반환합니다. (LAKEHOUSE_ROOT 하위만 삭제)"""
    path = os.path.join(LAKEHOUSE_ROOT, name)
    if os.path.exists(path):
        shutil.rmtree(path)
    os.makedirs(LAKEHOUSE_ROOT, exist_ok=True)
    return path


def read_commit(table_path: str, version: int) -> list:
    """_delta_log/000...0N.json 커밋 파일을 읽어 action 목록(JSON Lines)을 반환합니다."""
    commit_file = os.path.join(table_path, "_delta_log", f"{version:020d}.json")
    with open(commit_file, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def commit_versions(table_path: str) -> list:
    files = glob.glob(os.path.join(table_path, "_delta_log", "*.json"))
    return sorted(int(os.path.basename(p).split(".")[0]) for p in files)


def active_files(table_path: str, as_of_version: int = None) -> dict:
    """
    Delta 로그 리플레이(Log Replay): 커밋 0부터 순서대로 add/remove 를 적용해
    '현재 테이블을 구성하는 파일 목록 + 파일별 통계(stats)'를 계산합니다.
    (실제 엔진도 체크포인트 + 이후 JSON 커밋을 같은 방식으로 리플레이합니다.)
    """
    files = {}
    for v in commit_versions(table_path):
        if as_of_version is not None and v > as_of_version:
            break
        for action in read_commit(table_path, v):
            if "add" in action:
                add = action["add"]
                files[add["path"]] = json.loads(add["stats"]) if add.get("stats") else {}
            elif "remove" in action:
                files.pop(action["remove"]["path"], None)
    return files


def parquet_files_on_disk(table_path: str) -> list:
    return sorted(
        os.path.relpath(p, table_path)
        for p in glob.glob(os.path.join(table_path, "**", "*.parquet"), recursive=True)
        if "_delta_log" not in p
    )


def banner(title: str):
    print("=" * 75)
    print(title)
    print("=" * 75)
