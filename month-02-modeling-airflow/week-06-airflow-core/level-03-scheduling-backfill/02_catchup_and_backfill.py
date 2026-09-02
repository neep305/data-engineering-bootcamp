#!/usr/bin/env python3
"""
Week 06 - Level 3 - 실습 02: Catchup=False 설정과 CLI Backfill 시뮬레이터
"""
from datetime import datetime, timedelta

def simulate_backfill(dag_id: str, start_date: datetime, end_date: datetime, is_catchup: bool):
    print("=" * 75)
    print(f"🚀 [Catchup & Backfill Simulator] DAG='{dag_id}' (catchup={is_catchup})")
    print("=" * 75)
    print(f"📌 DAG start_date: {start_date.strftime('%Y-%m-%d')}")
    print(f"📌 현재 시스템 시각 : {end_date.strftime('%Y-%m-%d')}")

    days_diff = (end_date - start_date).days

    if is_catchup:
        print(f"\n⚠️ [위험] catchup=True 상태입니다! 과거 {days_diff}일 치의 모든 DagRun({days_diff}개)이 한 번에 트리거됩니다.")
        for d in range(min(days_diff, 5)):
            target = start_date + timedelta(days=d)
            print(f"  🔥 [폭풍 실행] DagRun 트리거 -> logical_date={target.strftime('%Y-%m-%d')}")
        if days_diff > 5:
            print(f"  ... 외 {days_diff - 5}개 과거 실행 인스턴스가 동시 폭주하여 DB/클러스터 마비 위험!")
    else:
        print(f"\n✅ [안전] catchup=False 상태입니다. 과거 {days_diff}일 치를 무시하고 가장 최근 1개 주기만 실행합니다.")
        print(f"  🟢 [정상 실행] 오직 최신 주기만 트리거 -> logical_date={(end_date - timedelta(days=1)).strftime('%Y-%m-%d')}")

    print("\n🛠️ [올바른 과거 데이터 복구: CLI Backfill 명령어 사용]")
    print(f"  👉 airflow dags backfill -s {start_date.strftime('%Y-%m-%d')} -e {(start_date + timedelta(days=3)).strftime('%Y-%m-%d')} --reset-dagruns {dag_id}")

def main():
    start = datetime(2026, 1, 1)
    now = datetime(2026, 8, 30)

    # 1. 잘못된 catchup=True 시뮬레이션
    simulate_backfill("sales_pipeline_bad", start, now, is_catchup=True)
    print("\n" + "="*75 + "\n")
    # 2. 올바른 catchup=False 시뮬레이션
    simulate_backfill("sales_pipeline_good", start, now, is_catchup=False)

    print("\n🎉 Level 3 - 02 실습 완료!")

if __name__ == "__main__":
    main()
