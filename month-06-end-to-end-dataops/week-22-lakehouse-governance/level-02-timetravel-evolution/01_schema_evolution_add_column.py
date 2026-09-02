#!/usr/bin/env python3
"""
Week 22 - Level 2 - 실습 01: Delta Lake Schema Evolution (.option('mergeSchema', 'true'))
"""
def simulate_schema_evolution():
    print("=" * 75)
    print("🚀 [Schema Evolution] 스키마 변경 시 전체 테이블 재적재 없이 컬럼 자동 병합")
    print("=" * 75)

    base_schema = ["user_id: string", "amount: double"]
    print(f"📌 v1 원본 스키마: {base_schema}")

    incoming_batch_schema = ["user_id: string", "amount: double", "discount_code: string"]
    print(f"📦 신규 유입 데이터: {incoming_batch_schema} ('discount_code' 컬럼 추가됨)")

    # mergeSchema 적용
    evolved_schema = list(set(base_schema + incoming_batch_schema))
    print(f"✨ [mergeSchema=true 병합 결과]: {sorted(evolved_schema)}")
    print("  👉 기존 v1 Parquet 파일들을 읽을 때는 discount_code 컬럼이 자동으로 null로 채워짐")

def main():
    simulate_schema_evolution()
    print("\n🎉 Level 2 - 01 실습 완료!")

if __name__ == "__main__":
    main()
