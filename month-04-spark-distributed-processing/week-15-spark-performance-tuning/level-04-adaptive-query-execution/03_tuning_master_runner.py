#!/usr/bin/env python3
"""
Week 15 - Level 4 - 실습 03: Spark Performance Tuning 전체 실습 마스터 러너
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
        ("level-01-data-skew-salting/01_data_skew_detector.py", "Level 1-01: Data Skew Detector"),
        ("level-01-data-skew-salting/02_salting_skew_resolver.py", "Level 1-02: Salting Skew Resolver"),
        ("level-02-join-optimization/01_broadcast_hash_join.py", "Level 2-01: Broadcast Hash Join"),
        ("level-02-join-optimization/02_sort_merge_join_analysis.py", "Level 2-02: Sort-Merge Join Analysis"),
        ("level-03-partition-strategy/01_repartition_vs_coalesce.py", "Level 3-01: Repartition vs Coalesce"),
        ("level-03-partition-strategy/02_bucketing_table_writer.py", "Level 3-02: Spark Bucketing"),
        ("level-04-adaptive-query-execution/01_aqe_skew_coalesce_sim.py", "Level 4-01: AQE Dynamic Optimization"),
        ("level-04-adaptive-query-execution/02_dynamic_partition_pruning.py", "Level 4-02: Dynamic Partition Pruning")
    ]

    success = 0
    for rel_path, title in tasks:
        full_path = os.path.join(base_dir, rel_path)
        if run_task(full_path, title):
            success += 1

    print("\n" + "=" * 75)
    print(f"🏁 Week 15 Spark Tuning 전체 실습 검증 완료: {success}/{len(tasks)} 성공")
    print("=" * 75)

if __name__ == "__main__":
    main()
