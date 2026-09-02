#!/usr/bin/env python3
"""
Week 07 - Level 2 - 실습 03: Deferrable Operator & Triggerer 기반 워커 슬롯 낭비 방지
"""
def explain_sensor_modes():
    modes = {
        "mode='poke'": "센서가 완료될 때까지 워커 슬롯(Worker Slot)을 계속 점유한 채 Sleep. (워커 고갈 유발)",
        "mode='reschedule'": "대기 시간 동안 워커 슬롯을 반납(Unschedule)하고 poke_interval 후 다시 스케줄링.",
        "Deferrable Operator (defer=True)": "Airflow 2.2+의 비동기 Triggerer 데몬에 I/O 대기를 위임하여 워커 슬롯 점유율 0% 달성."
    }

    print("=" * 75)
    print("🚀 [Sensor Resource Optimization] 센서 모드별 워커 자원 사용 비교")
    print("=" * 75)
    for m, desc in modes.items():
        print(f"📌 {m:<35} ➔ {desc}")

    print("\n💡 엔터프라이즈 권장사항: 장시간(10분 이상) 대기하는 S3/외부 API 센서는")
    print("   반드시 Deferrable Operator 또는 mode='reschedule'을 적용해야 합니다.")
    print("🎉 Level 2 - 03 실습 완료!")

if __name__ == "__main__":
    explain_sensor_modes()
