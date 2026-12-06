#!/usr/bin/env python3
"""
Week 22 - Level 4 - 실습 03: Lakehouse Governance & Open Formats 전체 실습 마스터 러너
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
    if result.returncode != 0:
        # Spark/Ivy 는 정상 실행 중에도 stderr 에 로그를 남기므로, 실패한 경우에만 마지막 부분을 출력
        print("⚠️ Stderr (마지막 40줄):\n" + "\n".join(result.stderr.splitlines()[-40:]))
    return result.returncode == 0

def main():
    base_dir = os.path.dirname(os.path.dirname(__file__))
    tasks = [
        ("level-01-lakehouse-acid/01_lakehouse_acid_transactions.py", "Level 1-01: Delta Lake ACID & OCC (delta-spark)"),
        ("level-01-lakehouse-acid/02_snapshot_commit_log.py", "Level 1-02: _delta_log Commit Log & Replay"),
        ("level-02-timetravel-evolution/01_schema_evolution_add_column.py", "Level 2-01: Schema Evolution"),
        ("level-02-timetravel-evolution/02_time_travel_historical_query.py", "Level 2-02: Time Travel Queries"),
        ("level-03-lake-optimization/01_small_file_compaction.py", "Level 3-01: File Compaction OPTIMIZE"),
        ("level-03-lake-optimization/02_z_order_clustering.py", "Level 3-02: Z-Order Multi-dimensional Clustering"),
        ("level-04-data-governance/02_governance_data_catalog.py", "Level 4-02: Data Governance & PII Masking")
    ]

    success = 0
    for rel_path, title in tasks:
        full_path = os.path.join(base_dir, rel_path)
        if run_task(full_path, title):
            success += 1

    print("\n" + "=" * 75)
    print(f"🏁 Week 22 Lakehouse Governance 전체 실습 검증 완료: {success}/{len(tasks)} 성공")
    print("=" * 75)
    if success != len(tasks):
        sys.exit(1)

if __name__ == "__main__":
    main()
