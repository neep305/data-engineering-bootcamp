#!/usr/bin/env python3
"""
Week 06 - Level 2 - 실습 01: Airflow 2.0+ TaskFlow API (@dag, @task) 파이프라인
"""
import json
from datetime import datetime

# TaskFlow 데코레이터 원리 시뮬레이션
def task(func):
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)
    wrapper.__name__ = func.__name__
    return wrapper

def dag(dag_id, schedule=None, start_date=None, catchup=False):
    def decorator(func):
        def wrapper(*args, **kwargs):
            return func(*args, **kwargs)
        wrapper.dag_id = dag_id
        return wrapper
    return decorator

@dag(dag_id="taskflow_api_demo", schedule="@daily", start_date=datetime(2026, 8, 1), catchup=False)
def taskflow_etl_pipeline():
    
    @task
    def extract_order_data() -> dict:
        """주문 데이터 추출 (반환값은 내부적으로 XCom에 자동 push됨)"""
        print("📥 [TaskFlow: Extract] 원천 API로부터 3건의 주문 데이터 추출")
        return {"orders": [{"id": 1, "amount": 50000}, {"id": 2, "amount": 120000}, {"id": 3, "amount": 35000}]}

    @task
    def transform_order_summary(raw_payload: dict) -> dict:
        """추출 데이터를 인자로 받아 변환 (XCom에서 자동 pull)"""
        orders = raw_payload.get("orders", [])
        total_amount = sum(o["amount"] for o in orders)
        avg_amount = total_amount / len(orders) if orders else 0
        print(f"🧹 [TaskFlow: Transform] 총 매출: {total_amount:,}원, 평균 객단가: {avg_amount:,.0f}원 산출")
        return {"total_amount": total_amount, "order_count": len(orders), "avg_amount": avg_amount}

    @task
    def load_to_dw(summary: dict):
        """최종 집계 데이터를 데이터 웨어하우스에 적재"""
        print(f"💾 [TaskFlow: Load] Data Warehouse 적재 완료: {summary}")

    # Python 함수 호출 방식으로 의존성 및 XCom 데이터 흐름 정의
    data = extract_order_data()
    summary = transform_order_summary(data)
    load_to_dw(summary)

if __name__ == "__main__":
    print("=" * 70)
    print("🚀 [TaskFlow API] @dag 및 @task 데코레이터 기반 ETL 실행")
    print("=" * 70)
    pipeline_func = taskflow_etl_pipeline()
    print("\n🎉 Level 2 - 01 실습 완료!")
