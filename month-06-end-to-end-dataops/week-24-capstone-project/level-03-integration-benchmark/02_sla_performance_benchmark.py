#!/usr/bin/env python3
"""
Week 24 - Level 3 - 실습 02: Capstone 파이프라인 SLA 및 대용량 부하 벤치마크

실제 PySpark 엔진(CapstoneSparkEngine)이 N건의 합성 이벤트를 Bronze ➔ Silver ➔ Gold
로 처리하는 데 걸린 실제 벽시계 시간(wall-clock)을 측정하여 처리량(throughput)을
산출합니다. 하드코딩/시뮬레이션 수치가 아니라 실제 Spark 잡의 실측치입니다.

※ 로컬 local[*] 실측치이므로 클러스터/데이터 규모에 따라 값은 달라집니다. 벤치마크의
   목적은 "실제로 측정하는 방법"과 "실측 기반으로 보고하는 습관"을 익히는 것입니다.
"""
import os
import sys
import time
from importlib import import_module


def _generate_synthetic_events(num_events: int) -> list:
    """벤치마크용 합성 이벤트 생성 (100명 유저에 분산)."""
    return [
        {
            "event_id": f"E-{i}",
            "user_id": f"U-{i % 100}",
            "event_type": "PAYMENT",
            "amount": (i % 50 + 1) * 1000,
            "event_time": "2026-08-30T10:00:00",
        }
        for i in range(1, num_events + 1)
    ]


def benchmark_capstone_pipeline(num_events: int = 10000):
    print("=" * 75)
    print(f"🚀 [Capstone SLA Benchmark] {num_events:,}건 대용량 스트림 부하 벤치마크 (Real Spark)")
    print("=" * 75)

    sys.path.append(os.path.dirname(__file__))
    engine_mod = import_module("01_capstone_e2e_engine")
    engine = engine_mod.CapstoneSparkEngine()

    try:
        batch_data = _generate_synthetic_events(num_events)

        # 실제 Spark 잡의 벽시계 시간 측정
        t0 = time.perf_counter()
        res = engine.run_full_pipeline(batch_data)
        elapsed = time.perf_counter() - t0

        throughput = num_events / elapsed
        print(f"⚡ 총 소요 시간   : {elapsed:.3f} 초 (실측 wall-clock)")
        print(f"📈 초당 처리량    : {throughput:,.0f} records/sec")
        print(f"🥉 Bronze 수집    : {res['bronze_rows']:,}건")
        print(f"🥈 Silver 정제    : {res['silver_rows']:,}건")
        print(f"🥇 Gold 세그먼트  : {res['gold_mart_rows']:,}건")
        print(f"⏱️ E2E Latency    : {res['latency_ms']:.2f} ms")
    finally:
        engine.stop()

    return {"num_events": num_events, "elapsed_sec": elapsed, "throughput_rps": throughput}


def main():
    benchmark_capstone_pipeline(10000)
    print("\n🎉 Level 3 - 02 실습 완료!")


if __name__ == "__main__":
    main()
