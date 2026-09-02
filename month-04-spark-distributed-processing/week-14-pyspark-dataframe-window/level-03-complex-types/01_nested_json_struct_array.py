#!/usr/bin/env python3
"""
Week 14 - Level 3 - 실습 01: 중첩 JSON 및 StructType/ArrayType 다루기
"""
import json

def process_nested_structs():
    print("=" * 75)
    print("🚀 [Complex Data Types] 중첩 JSON Struct 및 Array 데이터 처리")
    print("=" * 75)

    sample_user_event = {
        "user_id": "U-1001",
        "user_profile": {
            "name": "Jason",
            "device": {"os": "iOS", "version": "17.4"}
        },
        "tags": ["premium", "early_adopter", "tech"]
    }

    # PySpark 문법 대응: col("user_profile.device.os")
    os_name = sample_user_event["user_profile"]["device"]["os"]
    has_premium_tag = "premium" in sample_user_event["tags"]

    print(f"📌 중첩 구조체 접근: user_profile.device.os ➔ '{os_name}'")
    print(f"📌 배열 포함 여부 (array_contains): 'premium' 존재 ➔ {has_premium_tag}")

def main():
    process_nested_structs()
    print("\n🎉 Level 3 - 01 실습 완료!")

if __name__ == "__main__":
    main()
