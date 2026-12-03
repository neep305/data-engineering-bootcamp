#!/usr/bin/env python3
"""
Week 17 - Level 4 - 실습 02: Magic Byte + Schema ID 4바이트 Wire Format 패킹

이 실습은 fastavro 로 '실제' Avro 바이너리 직렬화를 수행하고, Confluent 표준
Wire Format 을 손수 조립하여 그 구조를 정확히 학습합니다.
  Wire Format = [Magic Byte 0x00] + [Schema ID 4B Big-Endian] + [Avro 바이너리 payload]

그 바이트를 실제 Kafka 토픽(w17.avro-events)에 생산하고 다시 소비하여
매직바이트/스키마ID 를 벗겨낸 뒤 fastavro.schemaless_reader 로 복원, 왕복 일치를
검증합니다. 추가로 v1→v2 스키마 진화(하위 호환) 역직렬화도 실증합니다.

📝 주의: 여기서는 라이브 Confluent Schema Registry 없이 fastavro 로 '진짜' Avro 를
   사용합니다. 프로덕션에서는 Schema Registry 가 스키마를 등록/버전관리하고 4바이트
   Schema ID 를 발급하며, Serializer 가 자동으로 이 Wire Format 을 붙입니다.
   (본 실습의 Schema ID 는 학습용 고정값입니다.)
"""
import io
import json
import os
import struct
import sys

import fastavro
from confluent_kafka import Consumer, Producer

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from w17_common import BOOTSTRAP, get_admin, recreate_topic  # noqa: E402

TOPIC = "w17.avro-events"
GROUP = "w17-avro-consumer"
SCHEMA_ID = 1001  # 학습용 고정 Schema ID (프로덕션에서는 Registry 가 발급)
MAGIC_BYTE = b"\x00"
SCHEMA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "01_avro_schema_evolution.json")


def load_schemas() -> tuple[dict, dict]:
    with open(SCHEMA_PATH, encoding="utf-8") as f:
        doc = json.load(f)
    return fastavro.parse_schema(doc["v1"]), fastavro.parse_schema(doc["v2"])


def encode(parsed_schema, record: dict, schema_id: int) -> bytes:
    """Avro 직렬화 후 Confluent Wire Format 조립."""
    buf = io.BytesIO()
    fastavro.schemaless_writer(buf, parsed_schema, record)
    return MAGIC_BYTE + struct.pack(">I", schema_id) + buf.getvalue()


def decode(wire: bytes, parsed_schema) -> tuple[int, dict]:
    """Wire Format 해체: 매직바이트 검증 → Schema ID 추출 → Avro payload 복원."""
    assert wire[0:1] == MAGIC_BYTE, f"Magic Byte 불일치: {wire[0:1]!r}"
    schema_id = struct.unpack(">I", wire[1:5])[0]
    record = fastavro.schemaless_reader(io.BytesIO(wire[5:]), parsed_schema)
    return schema_id, record


def main():
    print("=" * 75)
    print("🚀 [Confluent Wire Format] Magic Byte + Schema ID + Avro (fastavro 실직렬화)")
    print("=" * 75)

    schema_v1, schema_v2 = load_schemas()
    admin = get_admin()
    recreate_topic(admin, TOPIC, num_partitions=1, replication_factor=1)

    records = [
        {"event_id": "EVT-001", "user_id": "U1", "amount": 99.50, "currency": "USD", "payment_channel": "mobile_app"},
        {"event_id": "EVT-002", "user_id": "U2", "amount": 12.00, "currency": "KRW", "payment_channel": None},
        {"event_id": "EVT-003", "user_id": "U3", "amount": 250.75, "currency": "EUR", "payment_channel": "web"},
    ]

    # 1) 실제 직렬화 + Wire Format → Kafka 생산
    producer = Producer({"bootstrap.servers": BOOTSTRAP, "acks": "all"})
    for rec in records:
        wire = encode(schema_v2, rec, SCHEMA_ID)
        producer.produce(TOPIC, key=rec["event_id"], value=wire)
    producer.flush(15)

    sample = encode(schema_v2, records[0], SCHEMA_ID)
    print("📦 [Wire Format 구조 예시] 첫 레코드")
    print(f"  • Magic Byte : {sample[0:1].hex()} (1 byte)")
    print(f"  • Schema ID  : {sample[1:5].hex()} (ID={SCHEMA_ID}, 4 bytes, big-endian)")
    print(f"  • Avro payload: {len(sample) - 5} bytes (JSON 대비 압축된 바이너리)")
    print(f"  • 전체 {len(sample)} bytes → 토픽 '{TOPIC}' 에 {len(records)}건 생산")

    # 2) Kafka 소비 → Wire Format 해체 → 복원
    consumer = Consumer(
        {
            "bootstrap.servers": BOOTSTRAP,
            "group.id": GROUP,
            "auto.offset.reset": "earliest",
            "enable.auto.commit": False,
        }
    )
    consumer.subscribe([TOPIC])
    decoded = []
    import time

    deadline = time.time() + 15
    try:
        while len(decoded) < len(records) and time.time() < deadline:
            msg = consumer.poll(1.0)
            if msg is None or msg.error():
                continue
            sid, rec = decode(msg.value(), schema_v2)
            assert sid == SCHEMA_ID, f"복원된 Schema ID 불일치: {sid}"
            decoded.append(rec)
    finally:
        consumer.close()

    print(f"\n🔍 [소비/복원] {len(decoded)}건 역직렬화 완료 (모두 Schema ID={SCHEMA_ID} 확인)")
    for rec in decoded:
        print(f"   ↩ {rec}")

    # 3) 왕복 일치 자체 검증
    assert decoded == records, "왕복(round-trip) 결과가 원본과 일치하지 않음"
    print("✅ 자체 검증 통과: Avro Wire Format 왕복(round-trip) 완전 일치")

    # 4) 스키마 진화(하위 호환) 실증: v1 로 기록 → v2 리더로 읽기
    v1_record = {"event_id": "EVT-900", "user_id": "U9", "amount": 5.0, "currency": "USD"}
    buf = io.BytesIO()
    fastavro.schemaless_writer(buf, schema_v1, v1_record)
    buf.seek(0)
    evolved = fastavro.schemaless_reader(buf, schema_v1, schema_v2)  # writer=v1, reader=v2
    print(f"\n🧬 [스키마 진화] v1 기록 → v2 리더 복원: {evolved}")
    assert evolved["payment_channel"] is None, "v2 추가 필드는 default(null)로 채워져야 함"
    print("✅ 자체 검증 통과: v1 데이터를 v2 리더가 하위 호환으로 정상 복원(default 적용)")

    print("\n💡 Magic Byte(0x00): 이 메시지가 Confluent Wire Format 임을 표시하는 버전 마커.")
    print("💡 4바이트 Schema ID: 컨슈머가 Registry 에서 정확한 스키마를 조회하는 열쇠.")
    print("🎉 Level 4 - 02 실습 완료!")


if __name__ == "__main__":
    main()
