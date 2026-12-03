#!/usr/bin/env python3
"""
Week 17 - Level 4 - 실습 03: Kafka Internals & Architecture 전체 마스터 러너

실제 브로커(localhost:9092)를 대상으로 Level 1~4 전체 실습을 end-to-end 로
실행하고, 각 단계의 성공을 assert 로 검증한 뒤 종합 결과를 출력합니다.
"""
import io
import json
import os
import subprocess
import sys

import fastavro

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

STAGES = [
    ("level-01-topic-partitions/03_kafka_cluster_runner.py", "Level 1: Topic/Partition & 전달 보장"),
    ("level-02-reliability-compression/03_reliability_runner.py", "Level 2: 무유실 프로듀서 & 압축"),
    ("level-03-consumer-rebalance/03_rebalance_runner.py", "Level 3: 컨슈머 그룹 & 무중단 리밸런스"),
    ("level-04-schema-registry-avro/02_schema_registry_serializer.py", "Level 4: Schema Registry Avro Wire Format"),
]


def run_stage(rel_path: str, title: str) -> bool:
    print("\n" + "=" * 75)
    print(f"🚀 [실행 검증] {title}")
    print("=" * 75)
    result = subprocess.run([sys.executable, os.path.join(BASE_DIR, rel_path)], text=True)
    ok = result.returncode == 0
    print(f"{'✅' if ok else '❌'} {title} → returncode={result.returncode}")
    return ok


def validate_avro_schema() -> bool:
    """Level 4 스키마 JSON 의 v1/v2 가 유효한 Avro 스키마인지 사전 검증."""
    path = os.path.join(BASE_DIR, "level-04-schema-registry-avro", "01_avro_schema_evolution.json")
    with open(path, encoding="utf-8") as f:
        doc = json.load(f)
    v1 = fastavro.parse_schema(doc["v1"])
    v2 = fastavro.parse_schema(doc["v2"])
    # 하위 호환성 스모크 테스트: v1 기록을 v2 리더로 복원
    buf = io.BytesIO()
    fastavro.schemaless_writer(buf, v1, {"event_id": "x", "user_id": "y", "amount": 1.0, "currency": "USD"})
    buf.seek(0)
    rec = fastavro.schemaless_reader(buf, v1, v2)
    return rec.get("payment_channel") is None


def main():
    print("=" * 75)
    print("🏁 Week 17 - Apache Kafka Internals 전체 실습 마스터 러너")
    print("=" * 75)

    print("\n🔎 사전 검증: Avro v1/v2 스키마 유효성 & 하위 호환성")
    assert validate_avro_schema(), "Avro 스키마 검증 실패"
    print("✅ Avro 스키마 검증 통과")

    results = []
    for rel_path, title in STAGES:
        ok = run_stage(rel_path, title)
        assert ok, f"[{title}] 단계 실패 — 마스터 러너 중단"
        results.append((title, ok))

    print("\n" + "=" * 75)
    print("🏆 [Week 17 종합 결과]")
    print("=" * 75)
    for title, ok in results:
        print(f"  {'✅' if ok else '❌'} {title}")
    success = sum(1 for _, ok in results if ok)
    print(f"\n📊 통과: {success}/{len(results)} 단계")
    assert success == len(results), "일부 단계가 실패했습니다"

    print("\n🎉🎉 Week 17 Kafka Internals 전체 실습 검증 완료! 🎉🎉")
    print("=" * 75)


if __name__ == "__main__":
    main()
