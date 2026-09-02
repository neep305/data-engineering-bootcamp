#!/usr/bin/env python3
"""
Week 17 - Level 4 - 실습 02: Confluent Schema Registry Wire Format 패킹 시뮬레이터
"""
import struct
import json

def pack_confluent_avro_wire_format(schema_id: int, payload_dict: dict) -> bytes:
    print("=" * 75)
    print(f"🚀 [Confluent Schema Registry] Wire Format 패킹 (Schema ID: {schema_id})")
    print("=" * 75)

    # Confluent 표준 Wire Format:
    # [1 Byte: Magic Byte (0x00)] + [4 Bytes: Schema ID (Big-Endian)] + [N Bytes: Avro Binary Payload]
    magic_byte = b'\x00'
    schema_id_bytes = struct.pack('>I', schema_id)
    avro_payload_bytes = json.dumps(payload_dict).encode('utf-8')

    wire_message = magic_byte + schema_id_bytes + avro_payload_bytes
    print(f"📦 [Wire Format Structure]:")
    print(f"  • Magic Byte : {magic_byte.hex()} (1 byte)")
    print(f"  • Schema ID  : {schema_id_bytes.hex()} (ID={schema_id}, 4 bytes)")
    print(f"  • Data Length: {len(avro_payload_bytes)} bytes")
    print(f"  • 전체 바이너리: {wire_message[:20]} ... (총 {len(wire_message)} bytes)")

    # 역직렬화 검증
    unpacked_id = struct.unpack('>I', wire_message[1:5])[0]
    print(f"\n🔍 [Consumer Deserialization] 복원된 Schema ID: {unpacked_id} (Registry에서 해당 스키마 자동 다운로드)")
    return wire_message

def main():
    sample_data = {"event_id": "EVT-889", "user_id": "U1", "amount": 99.5, "currency": "USD"}
    pack_confluent_avro_wire_format(schema_id=42, payload_dict=sample_data)
    print("\n🎉 Level 4 - 02 실습 완료!")

if __name__ == "__main__":
    main()
