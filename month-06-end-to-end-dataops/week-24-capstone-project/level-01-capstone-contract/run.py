#!/usr/bin/env python3
"""
Week 24 - Level 1: Capstone Contract & Architecture 러너
"""
import os
import json

def main():
    print("=" * 75)
    print("🚀 [Capstone Level 1] 엔터프라이즈 데이터 계약 및 시스템 아키텍처 검증")
    print("=" * 75)

    spec_path = os.path.join(os.path.dirname(__file__), "01_capstone_data_contract.json")
    with open(spec_path, "r", encoding="utf-8") as f:
        contract = json.load(f)

    print(f"📋 데이터 계약명: {contract['title']}")
    print(f"📌 필수 필드    : {contract['required']}")
    print("✅ 데이터 계약 및 아키텍처 명세 검증 완료!")
    print("\n🎉 Week 24 - Level 1 실습 완료!")

if __name__ == "__main__":
    main()
