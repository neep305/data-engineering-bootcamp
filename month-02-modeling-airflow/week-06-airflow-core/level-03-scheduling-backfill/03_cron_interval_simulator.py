#!/usr/bin/env python3
"""
Week 06 - Level 3 - 실습 03: Airflow Cron Schedule & Preset 파서 및 실행 주기 계산기
"""
def parse_airflow_schedule(schedule_expr: str):
    presets = {
        "@once": "수동으로 1회만 실행",
        "@hourly": "매시간 정각 (0 * * * *)",
        "@daily": "매일 자정 00:00 (0 0 * * *)",
        "@weekly": "매주 일요일 자정 (0 0 * * 0)",
        "@monthly": "매월 1일 자정 (0 0 1 * *)"
    }

    if schedule_expr in presets:
        return f"프리셋: {presets[schedule_expr]}"

    parts = schedule_expr.split()
    if len(parts) != 5:
        return "잘못된 Cron 형식 (5개 필드 필요: 분 시 일 월 요일)"

    minute, hour, day_of_month, month, day_of_week = parts
    desc = f"분={minute}, 시={hour}, 일={day_of_month}, 월={month}, 요일={day_of_week}"
    
    if minute == "0" and hour == "3" and day_of_week == "1-5":
        desc += " ➔ [주중 월~금 새벽 03:00에 실행]"
    elif minute == "*/15":
        desc += " ➔ [15분 간격 주기적 실행]"
    
    return desc

def main():
    print("=" * 70)
    print("🚀 [Airflow Schedule Parser] 실무 스케줄 표현식 분석")
    print("=" * 70)

    schedules = [
        "@daily",
        "@hourly",
        "0 3 * * 1-5",
        "*/15 * * * *",
        "30 23 * * 0"
    ]

    for sch in schedules:
        result = parse_airflow_schedule(sch)
        print(f"⏰ 표현식: {sch:<15} ➔ {result}")

    print("\n🎉 Level 3 - 03 실습 완료!")

if __name__ == "__main__":
    main()
