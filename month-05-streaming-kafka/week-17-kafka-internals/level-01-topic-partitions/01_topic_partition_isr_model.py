#!/usr/bin/env python3
"""
Week 17 - Level 1 - 실습 01: Kafka 토픽, 파티션 및 복제본(ISR - In-Sync Replicas) 모델
"""
class MockKafkaCluster:
    def __init__(self, num_brokers: int = 3):
        self.num_brokers = num_brokers
        self.topics = {}

    def create_topic(self, name: str, partitions: int = 3, replication_factor: int = 3):
        self.topics[name] = {
            "partitions": partitions,
            "replication_factor": replication_factor,
            "partition_map": {}
        }
        for p in range(partitions):
            leader = p % self.num_brokers
            isr = [(leader + i) % self.num_brokers for i in range(replication_factor)]
            self.topics[name]["partition_map"][p] = {
                "leader": f"broker-{leader}",
                "isr": [f"broker-{b}" for b in isr]
            }
        print(f"🪣 [Topic Created] '{name}' (Partitions={partitions}, RF={replication_factor})")

def main():
    print("=" * 75)
    print("🚀 [Kafka Cluster Architecture] 토픽, 파티션 분산 및 Leader-ISR 복제 모델")
    print("=" * 75)

    cluster = MockKafkaCluster(num_brokers=3)
    cluster.create_topic("payment-events", partitions=3, replication_factor=3)

    topic_info = cluster.topics["payment-events"]
    for p_id, p_meta in topic_info["partition_map"].items():
        print(f"  📌 Partition #{p_id:<2} ➔ Leader: {p_meta['leader']:<10} | ISR: {p_meta['isr']}")

    print("\n💡 엔터프라이즈 원리: 프로듀서는 항상 Partition Leader와만 통신하며,")
    print("   Follower 브로커들은 Leader의 커밋 로그를 복제하여 ISR(동기화 복제본)을 유지합니다.")
    print("🎉 Level 1 - 01 실습 완료!")

if __name__ == "__main__":
    main()
