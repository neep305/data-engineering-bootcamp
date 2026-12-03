#!/usr/bin/env python3
"""
Week 17 - Level 1 - 실습 01: 파티션 분산 배치 및 Leader-ISR 복제본 모델

실제 Apache Kafka 브로커(localhost:9092)에 AdminClient 로 토픽을 생성하고,
클러스터 메타데이터를 조회하여 각 파티션의 실제 Leader 브로커 ID 와
ISR(In-Sync Replicas) 복제본 목록을 출력합니다.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from w17_common import create_topic, get_admin  # noqa: E402

TOPIC = "w17.payment-events"
NUM_PARTITIONS = 3


def main():
    print("=" * 75)
    print("🚀 [Kafka Cluster Architecture] 토픽, 파티션 분산 및 Leader-ISR 복제 모델")
    print("=" * 75)

    admin = get_admin()

    # 1) 실제 토픽 생성 (멱등: 이미 있으면 재사용). 단일 브로커 랩이므로 RF=1.
    create_topic(admin, TOPIC, num_partitions=NUM_PARTITIONS, replication_factor=1)
    print(f"🪣 [Topic Created] '{TOPIC}' (Partitions={NUM_PARTITIONS}, RF=1)")

    # 2) 클러스터 메타데이터에서 실제 파티션 → Leader/ISR 정보 조회
    metadata = admin.list_topics(timeout=10)
    brokers = list(metadata.brokers.values())
    print(f"\n🖥️  현재 클러스터 브로커: {[b.id for b in brokers]} (단일 브로커 랩)")

    topic_md = metadata.topics[TOPIC]
    assert topic_md.error is None, f"토픽 메타데이터 오류: {topic_md.error}"

    print(f"\n📊 [실제 파티션 배치] '{TOPIC}'")
    for p_id in sorted(topic_md.partitions.keys()):
        p_meta = topic_md.partitions[p_id]
        print(
            f"  📌 Partition #{p_id:<2} ➔ Leader: broker-{p_meta.leader:<3}"
            f"| Replicas: {list(p_meta.replicas)} | ISR: {list(p_meta.isrs)}"
        )

    # 3) 자체 검증: 파티션 수와 단일 브로커 리더 배치 확인
    assert len(topic_md.partitions) == NUM_PARTITIONS, "파티션 개수가 3이어야 합니다"
    for p_id, p_meta in topic_md.partitions.items():
        assert p_meta.leader == 1, "단일 브로커 랩에서는 모든 Leader 가 broker-1"
        assert list(p_meta.isrs) == [1], "단일 브로커 랩에서는 ISR = [1]"
    print("\n✅ 자체 검증 통과: 3개 파티션, 모든 Leader=broker-1, ISR=[1]")

    print("\n💡 엔터프라이즈 원리: 프로듀서는 항상 Partition Leader 와만 통신하며,")
    print("   Follower 브로커들은 Leader 의 커밋 로그를 복제하여 ISR(동기화 복제본)을 유지합니다.")
    print("💡 단일 브로커 랩이므로 leader=1, ISR=[1] 입니다. 프로덕션(RF=3)에서는")
    print("   각 파티션이 leader 1대 + follower 2대(ISR 총 3대)로 분산되어 무유실을 보장합니다.")
    print("🎉 Level 1 - 01 실습 완료!")


if __name__ == "__main__":
    main()
