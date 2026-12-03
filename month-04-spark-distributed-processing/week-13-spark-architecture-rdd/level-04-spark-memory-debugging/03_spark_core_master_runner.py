#!/usr/bin/env python3
"""
Week 13 - Level 4 - 실습 03: Spark Architecture & RDD Internals 전체 실습 마스터 러너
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
        ("level-01-rdd-basics/01_spark_context_rdd_basics.py", "Level 1-01: RDD Basics"),
        ("level-01-rdd-basics/02_rdd_transformations_actions.py", "Level 1-02: RDD WordCount"),
        ("level-02-shuffle-dependencies/01_narrow_vs_wide_dependency.py", "Level 2-01: Narrow vs Wide Dependency"),
        ("level-02-shuffle-dependencies/02_shuffle_partition_tuning.py", "Level 2-02: Shuffle Partitions Tuning"),
        ("level-02-shuffle-dependencies/03_dependency_visualizer.py", "Level 2-03: Dependency Visualizer"),
        ("level-03-catalyst-optimizer/01_catalyst_logical_plan.py", "Level 3-01: Catalyst Logical Plan"),
        ("level-03-catalyst-optimizer/02_explain_physical_plan.py", "Level 3-02: Physical Plan Explain"),
        ("level-04-spark-memory-debugging/01_spark_memory_architecture.py", "Level 4-01: Spark Memory Architecture"),
        ("level-04-spark-memory-debugging/02_oom_heap_dump_analyzer.py", "Level 4-02: OOM Heap Diagnoser")
    ]

    success = 0
    for rel_path, title in tasks:
        full_path = os.path.join(base_dir, rel_path)
        if run_task(full_path, title):
            success += 1

    print("\n" + "=" * 75)
    print(f"🏁 Week 13 Spark Architecture 전체 실습 검증 완료: {success}/{len(tasks)} 성공")
    print("=" * 75)

if __name__ == "__main__":
    main()
