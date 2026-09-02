#!/usr/bin/env python3
"""
Week 07 - Level 2 - 실습 01: File / S3Key Sensor 폴링 메커니즘 및 타임아웃 방어
"""
import time
import os

def simulate_file_sensor(target_file_path: str, poke_interval: int = 1, timeout: int = 5, mode: str = "poke"):
    print("=" * 75)
    print(f"🚀 [Sensor Simulator] mode='{mode}' (poke_interval={poke_interval}s, timeout={timeout}s)")
    print(f"🎯 감시 대상 파일: {target_file_path}")
    print("=" * 75)

    start_time = time.time()
    attempt = 1

    while True:
        elapsed = time.time() - start_time
        if elapsed > timeout:
            print(f"🚨 [AirflowSensorTimeout] {timeout}초 동안 파일이 도착하지 않아 센서가 FAILED 처리되었습니다!")
            return False

        print(f"👀 [Poke #{attempt}] 파일 도착 여부 확인 중... (경과 시간: {elapsed:.1f}s)")
        if os.path.exists(target_file_path):
            print(f"✅ [SUCCESS] 파일 감지 완료! ({target_file_path}) -> 후속 다운스트림 태스크 진행")
            return True

        attempt += 1
        time.sleep(poke_interval)

def main():
    target = "/tmp/daily_revenue_data.csv"
    if os.path.exists(target): os.remove(target)

    # 1. 파일이 없을 때 타임아웃 시뮬레이션
    print("\n--- [시나리오 1: 파일 미도착 시 타임아웃 방어] ---")
    simulate_file_sensor(target, poke_interval=1, timeout=3)

    # 2. 파일 생성 후 정상 감지 시뮬레이션
    print("\n--- [시나리오 2: 외부 시스템에서 파일 생성 후 센서 통과] ---")
    with open(target, "w") as f: f.write("dummy_data")
    simulate_file_sensor(target, poke_interval=1, timeout=3)

    if os.path.exists(target): os.remove(target)
    print("\n🎉 Level 2 - 01 실습 완료!")

if __name__ == "__main__":
    main()
