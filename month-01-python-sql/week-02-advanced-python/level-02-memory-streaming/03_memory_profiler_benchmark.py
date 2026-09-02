#!/usr/bin/env python3
"""
Level 2 - 실습 03: tracemalloc을 활용한 List vs Generator 메모리 점유율 벤치마크
"""
import tracemalloc
import time

def process_with_list(n: int = 500000) -> int:
    """모든 데이터를 리스트에 한 번에 담아서 처리 (O(N) 메모리)"""
    data = [{"id": i, "value": i * 2, "desc": "payload_test_string"} for i in range(n)]
    return sum(item["value"] for item in data)

def process_with_generator(n: int = 500000) -> int:
    """제너레이터로 데이터를 하나씩 스트리밍 처리 (O(1) 메모리)"""
    def stream_gen():
        for i in range(n):
            yield {"id": i, "value": i * 2, "desc": "payload_test_string"}
    
    return sum(item["value"] for item in stream_gen())

def run_benchmark():
    n_records = 500000
    print("=" * 70)
    print(f"🚀 [Memory Benchmark] {n_records:,}건 데이터 처리 메모리 측정")
    print("=" * 70)

    # 1. List 방식 측정
    tracemalloc.start()
    t0 = time.perf_counter()
    list_result = process_with_list(n_records)
    list_time = (time.perf_counter() - t0) * 1000
    current_mem, peak_mem_list = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    # 2. Generator 방식 측정
    tracemalloc.start()
    t0 = time.perf_counter()
    gen_result = process_with_generator(n_records)
    gen_time = (time.perf_counter() - t0) * 1000
    current_mem, peak_mem_gen = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    peak_mb_list = peak_mem_list / (1024 * 1024)
    peak_mb_gen = peak_mem_gen / (1024 * 1024)

    print("\n📊 벤치마크 측정 결과:")
    print(f"  [1] List (전체 적재)   : 피크 메모리 = {peak_mb_list:.2f} MB | 소요 시간 = {list_time:.2f} ms")
    print(f"  [2] Generator (스트리밍): 피크 메모리 = {peak_mb_gen:.4f} MB | 소요 시간 = {gen_time:.2f} ms")
    print("-" * 70)
    print(f"🔥 결과: Generator 방식이 메모리를 약 {peak_mb_list / max(peak_mb_gen, 0.0001):,.0f}배 절약했습니다!")
    print("\n🎉 Level 2 - 03 실습 완료!")

if __name__ == "__main__":
    run_benchmark()
