#!/usr/bin/env python3
"""
Week 14 - Level 4 - 실습 03: PySpark DataFrame & Window Functions 전체 실습 마스터 러너
"""
import subprocess
import sys
import os

def run_task(path, title):
    print("\n" + "=" * 75)
    print(f"🚀 [실행 검증] {title}")
    print("=" * 75)
    result = subprocess.run([sys.executable, path], capture_output=True, text=True)
    print(result.stdout)
    # Spark는 정상 실행 시에도 log4j 경고를 stderr로 출력하므로, 실패 시에만 노출
    if result.returncode != 0:
        print(f"❌ 실패 (exit={result.returncode})\nStderr:\n{result.stderr}")
    return result.returncode == 0

def main():
    base_dir = os.path.dirname(os.path.dirname(__file__))
    tasks = [
        ("level-01-dataframe-basics/01_spark_session_schema.py", "Level 1-01: Explicit StructType Schema"),
        ("level-01-dataframe-basics/02_dataframe_transformations.py", "Level 1-02: DataFrame Transformations"),
        ("level-02-window-functions/01_window_lead_lag_rank.py", "Level 2-01: Window Rank & Lag"),
        ("level-02-window-functions/02_running_cumulative_aggregates.py", "Level 2-02: Running Total"),
        ("level-03-complex-types/01_nested_json_struct_array.py", "Level 3-01: Nested Structs"),
        ("level-03-complex-types/02_explode_flatten_analytics.py", "Level 3-02: Explode Flatten"),
        ("level-04-vectorized-udf/01_standard_udf_bottleneck.py", "Level 4-01: Standard UDF Bottleneck"),
        ("level-04-vectorized-udf/02_pandas_vectorized_udf.py", "Level 4-02: Vectorized Pandas UDF")
    ]

    success = 0
    for rel_path, title in tasks:
        full_path = os.path.join(base_dir, rel_path)
        if run_task(full_path, title):
            success += 1

    print("\n" + "=" * 75)
    print(f"🏁 Week 14 PySpark DataFrame 전체 실습 검증 완료: {success}/{len(tasks)} 성공")
    print("=" * 75)

if __name__ == "__main__":
    main()
