#!/usr/bin/env python3
"""
Week 17 - Level 2 - 실습 02: Snappy vs Zstd vs Gzip 처리량 및 압축률 비교

동일한 현실적 JSON 메시지 배치(5000건)를 압축 코덱별로 각각의 토픽에 생산하고,
실제 produce+flush 벽시계 시간을 측정하여 코덱별 처리량(msgs/sec)을 비교합니다.

참고: confluent-kafka(librdkafka) 클라이언트는 전송된 압축 바이트 크기를 직접
노출하지 않으므로 여기서는 처리량(throughput)을 측정합니다. 압축률은 코덱 특성으로
설명합니다. librdkafka 에 특정 코덱이 없으면 해당 코덱은 건너뜁니다.
"""
import json
import os
import sys
import time

from confluent_kafka import KafkaException, Producer

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from w17_common import get_admin, recreate_topic  # noqa: E402

CODECS = ["none", "gzip", "snappy", "lz4", "zstd"]
BATCH = 5000


def build_batch(n: int) -> list[bytes]:
    """반복 패턴이 있는 현실적 JSON(압축 이득이 큰 형태) 메시지 배치 생성."""
    msgs = []
    for i in range(n):
        record = {
            "event_id": f"EVT-{i:08d}",
            "user_id": f"user_{i % 1000}",
            "event_type": "payment_completed",
            "amount": round((i % 500) + 0.99, 2),
            "currency": "USD",
            "channel": "mobile_app",
            "status": "SUCCESS",
        }
        msgs.append(json.dumps(record).encode("utf-8"))
    return msgs


def run_codec(codec: str, batch: list[bytes]) -> tuple[bool, int, float]:
    """해당 코덱으로 배치 생산. (성공여부, 전달건수, 소요초) 반환."""
    topic = f"w17.compress-{codec}"
    admin = get_admin()
    recreate_topic(admin, topic, num_partitions=3, replication_factor=1)

    delivered = {"count": 0}

    def on_delivery(err, msg):
        if err is None:
            delivered["count"] += 1

    producer = Producer(
        {
            "bootstrap.servers": "localhost:9092",
            "compression.type": codec,
            "linger.ms": 50,
            "batch.num.messages": 10000,
            "acks": "1",
        }
    )

    start = time.perf_counter()
    try:
        for value in batch:
            producer.produce(topic, value=value, callback=on_delivery)
            producer.poll(0)
        producer.flush(60)
    except (KafkaException, BufferError) as exc:
        print(f"   ⚠️ '{codec}' 코덱 사용 불가/오류 → 건너뜀 ({exc})")
        return False, 0, 0.0
    elapsed = time.perf_counter() - start
    return True, delivered["count"], elapsed


def main():
    print("=" * 75)
    print("🚀 [Kafka Compression Codecs] 처리량(Throughput) 실측 비교")
    print("=" * 75)

    batch = build_batch(BATCH)
    raw_bytes = sum(len(m) for m in batch)
    print(f"📦 배치: {BATCH:,}건, 원본(비압축) 총 {raw_bytes:,} bytes")

    print(f"\n{'Codec':<8} | {'전달건수':>8} | {'소요(s)':>8} | {'처리량(msgs/s)':>15}")
    print("-" * 55)

    tested = 0
    for codec in CODECS:
        ok, count, elapsed = run_codec(codec, batch)
        if not ok:
            continue
        tested += 1
        rate = count / elapsed if elapsed > 0 else 0
        print(f"{codec:<8} | {count:>8,} | {elapsed:>8.3f} | {rate:>15,.0f}")
        assert count == BATCH, f"'{codec}' 전달 건수 불일치: {count} != {BATCH}"

    print("\n✅ 자체 검증 통과: 테스트된 모든 코덱이 전 배치를 전달")
    assert tested >= 1, "최소 1개 코덱은 성공해야 함"

    print("\n💡 코덱 특성 요약(압축률은 데이터 특성에 따라 상이):")
    print("  • snappy: 매우 빠름, 중간 압축 → 실시간 스트리밍 기본값")
    print("  • zstd  : 고압축 + 준고속(Kafka 2.1+) → 대역폭·저장 최적 균형(강력 추천)")
    print("  • gzip  : 최고 압축, 느림 → 대역폭 제약 환경")
    print("  • none  : 압축 없음 → 초저지연 환경")
    print("🎉 Level 2 - 02 실습 완료!")


if __name__ == "__main__":
    main()
