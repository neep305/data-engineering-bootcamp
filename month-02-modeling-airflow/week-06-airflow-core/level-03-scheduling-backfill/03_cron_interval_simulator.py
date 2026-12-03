#!/usr/bin/env python3
"""
Week 06 - Level 3 - 실습 03: Cron 스케줄 & 프리셋의 실제 실행 주기 계산

- 아래 DAG 는 실제 cron 표현식("0 3 * * 1-5", 주중 새벽 3시)으로 스케줄됩니다.
- __main__ 에서는 Airflow 에 내장된 croniter 라이브러리로 각 표현식/프리셋의
  **실제 다음 실행 시각**을 계산해 출력합니다(하드코딩 문자열 아님).

검증:
  airflow dags details cron_schedule_demo    # timetable / schedule 확인
  python 03_cron_interval_simulator.py        # 실제 다음 실행 시각 계산
"""
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.empty import EmptyOperator

# Airflow가 스케줄 계산에 사용하는 프리셋 → cron 매핑
PRESET_TO_CRON = {
    "@hourly": "0 * * * *",
    "@daily": "0 0 * * *",
    "@weekly": "0 0 * * 0",
    "@monthly": "0 0 1 * *",
}

with DAG(
    dag_id="cron_schedule_demo",
    description="cron 표현식(주중 새벽 3시) 스케줄 데모",
    schedule="0 3 * * 1-5",
    start_date=datetime(2026, 8, 1),
    catchup=False,
    tags=["level3", "scheduling", "cron"],
) as dag:
    EmptyOperator(task_id="noop")


def next_runs(expr: str, base: datetime, n: int = 3):
    from croniter import croniter  # Airflow 의존성으로 항상 설치되어 있음

    cron = PRESET_TO_CRON.get(expr, expr)
    it = croniter(cron, base)
    return [it.get_next(datetime) for _ in range(n)]


if __name__ == "__main__":
    print(f"✅ DAG 생성 완료: {dag.dag_id} (schedule='0 3 * * 1-5')")
    base = datetime(2026, 8, 30, 0, 0, 0)
    print(f"\n⏰ 기준 시각 {base.isoformat()} 이후 실제 다음 실행 시각:")
    for expr in ["@hourly", "@daily", "0 3 * * 1-5", "*/15 * * * *", "30 23 * * 0"]:
        runs = ", ".join(t.isoformat() for t in next_runs(expr, base))
        print(f"  {expr:<15} ➔ {runs}")
