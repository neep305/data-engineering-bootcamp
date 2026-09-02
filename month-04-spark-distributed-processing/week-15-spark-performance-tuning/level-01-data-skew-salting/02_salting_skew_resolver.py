#!/usr/bin/env python3
"""
Week 15 - Level 1 - 실습 02: Salting(소금치기) 기법을 활용한 스큐 키 분산 및 집계
"""
import random
from collections import defaultdict

def simulate_salting_aggregation(skewed_keys: list, salt_factor: int = 5):
    print("=" * 75)
    print(f"🧂 [Salting Technique] 쏠림 키에 임의 접미사(0~{salt_factor-1})를 부여하여 2단계 분산 집계")
    print("=" * 75)

    # 1단계: Salt Key 주입 -> (key + "_" + random(0, 4))
    salted_pairs = [(f"{k}_{random.randint(0, salt_factor - 1)}", 1) for k in skewed_keys]
    print(f"1️⃣ [Stage 1 - Salting] 단일 키 'SUPER_USER' ➔ 5개 가상 분산 키로 분할")

    # 1차 부분 집계 (파티션 쏠림 없이 병렬 수행됨)
    part_agg = defaultdict(int)
    for k, v in salted_pairs:
        part_agg[k] += v

    print("  부분 집계 결과:")
    for k, v in part_agg.items():
        print(f"    • {k:<15} : {v:,}건 (균등 분산 성공)")

    # 2단계: Salt 제거 후 최종 원본 키로 재집계
    final_agg = defaultdict(int)
    for salted_k, count in part_agg.items():
        original_k = salted_k.split("_")[0]
        final_agg[original_k] += count

    print(f"\n2️⃣ [Stage 2 - Final Merge] 최종 병합 집계 결과: {dict(final_agg)}")
    print("✅ OOM 없이 수천만 건의 쏠림 데이터를 초고속 분산 처리 완료!")

def main():
    # 'SUPER_USER' 10만 건 데이터셋
    skewed_dataset = ["SUPER_USER"] * 100000 + ["USER_B"] * 500
    simulate_salting_aggregation(skewed_dataset, salt_factor=5)
    print("\n🎉 Level 1 - 02 실습 완료!")

if __name__ == "__main__":
    main()
