#!/usr/bin/env python3
"""
Week 06 - Level 1 - 실습 03: Airflow Task Test 시뮬레이터 (단일 태스크 단위 디버깅)
"""
import time
from datetime import datetime

def simulate_task_test(dag_id: str, task_id: str, logical_date: str):
    print("=" * 70)
    print(f"🧪 [Airflow CLI Test Sim] airflow tasks test {dag_id} {task_id} {logical_date}")
    print("=" * 70)
    print(f"📅 [Logical Date]      : {logical_date}")
    print(f"⚙️ [DAG ID / Task ID] : {dag_id} / {task_id}")
    print("⏳ Task 인스턴스 초기화 중 (DB 메타스토어 종속성 없이 격리 실행)...")
    
    t0 = time.perf_counter()
    # Mock Task 실행 로직
    if task_id == "extract_sales":
        print("  📥 [Task Execution] 원천 데이터베이스 연결 및 5,000건 추출 성공")
    elif task_id == "transform_sales":
        print("  🧹 [Task Execution] Null값 제거 및 비즈니스 마트 집계 변환 성공")
    else:
        print(f"  ⚡ [Task Execution] 태스크 '{task_id}' 실행 완료")

    elapsed_ms = (time.perf_counter() - t0) * 1000
    print(f"✅ [SUCCESS] Task '{task_id}' 완료! (소요 시간: {elapsed_ms:.2f}ms)")
    print("💡 실무 팁: 전체 DAG를 돌리지 않고 개별 태스크만 빠르게 디버깅할 때 'tasks test'를 사용합니다.")

def main():
    simulate_task_test("sales_daily_pipeline", "extract_sales", "2026-08-30")
    simulate_task_test("sales_daily_pipeline", "transform_sales", "2026-08-30")
    print("\n🎉 Level 1 - 03 실습 완료!")

if __name__ == "__main__":
    main()
