#!/usr/bin/env python3
"""
Week 17 - Level 4 - 실습 03: Kafka Internals & Architecture 전체 실습 마스터 러너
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
    if result.stderr:
        print(f"⚠️ Stderr: {result.stderr}")
    return result.returncode == 0

def main():
    base_dir = os.path.dirname(os.path.dirname(__file__))
    tasks = [
        ("level-01-topic-partitions/01_topic_partition_isr_model.py", "Level 1-01: Topic & ISR Model"),
        ("level-01-topic-partitions/02_offset_commit_semantics.py", "Level 1-02: Offset Delivery Semantics"),
        ("level-02-reliability-compression/01_producer_reliability_config.py", "Level 2-01: Zero Data Loss Producer"),
        ("level-02-reliability-compression/02_compression_snappy_gzip.py", "Level 2-02: Compression Codecs"),
        ("level-03-consumer-rebalance/01_consumer_group_rebalance.py", "Level 3-01: Consumer Rebalance Protocols"),
        ("level-03-consumer-rebalance/02_partition_assignor_strategy.py", "Level 3-02: Partition Assignors"),
        ("level-04-schema-registry-avro/02_schema_registry_serializer.py", "Level 4-02: Schema Registry Wire Format")
    ]

    success = 0
    for rel_path, title in tasks:
        full_path = os.path.join(base_dir, rel_path)
        if run_task(full_path, title):
            success += 1

    print("\n" + "=" * 75)
    print(f"🏁 Week 17 Kafka Architecture 전체 실습 검증 완료: {success}/{len(tasks)} 성공")
    print("=" * 75)

if __name__ == "__main__":
    main()
