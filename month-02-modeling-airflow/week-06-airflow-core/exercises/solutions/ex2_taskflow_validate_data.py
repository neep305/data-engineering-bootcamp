#!/usr/bin/env python3
"""
Week 06 - Level 2 - 실습 01: TaskFlow API(@dag, @task) 기반 현대적 ETL

[Week 06 Level 2 과제 정답] extract 와 transform 사이에 불량 데이터를 거르는 @task validate_data 추가

Airflow 2.0+ TaskFlow API 는 파이썬 함수 반환값을 자동으로 XCom push 하고,
다음 태스크의 인자로 넘기면 자동으로 XCom pull 하여 의존성을 연결합니다.

검증:
  airflow tasks test taskflow_api_demo extract_order_data 2026-08-30
  airflow tasks test taskflow_api_demo transform_order_summary 2026-08-30
  airflow dags test taskflow_api_demo 2026-08-30   # 전체 DAG 1회 실행
"""
from datetime import datetime

from airflow.decorators import dag, task


@dag(
    dag_id="taskflow_api_demo",
    schedule="@daily",
    start_date=datetime(2026, 8, 1),
    catchup=False,
    tags=["level2", "taskflow", "xcom"],
)
def taskflow_etl_pipeline():

    @task
    def extract_order_data() -> dict:
        """주문 데이터 추출 (반환값은 자동으로 XCom에 push)"""
        print("📥 [Extract] 원천 API로부터 3건의 주문 데이터 추출")
        return {"orders": [{"id": 1, "amount": 50000}, {"id": 2, "amount": 120000}, {"id": 3, "amount": 35000},
                           {"id": 4, "amount": -5000}, {"id": None, "amount": 8000}]}  # 불량 2건 포함

    @task
    def validate_data(raw_payload: dict) -> dict:
        """불량 주문(id 누락, amount 누락/숫자 아님/0 이하)을 사전에 제거하는 품질 게이트"""
        valid, rejected = [], []
        for order in raw_payload.get("orders", []):
            amount = order.get("amount")
            is_number = isinstance(amount, (int, float)) and not isinstance(amount, bool)
            if order.get("id") is None or not is_number or amount <= 0:
                rejected.append(order)
            else:
                valid.append(order)
        print(f"🛡️ [Validate] 정상 {len(valid)}건 통과, 불량 {len(rejected)}건 제외: {rejected}")
        return {"orders": valid, "rejected_count": len(rejected)}

    @task
    def transform_order_summary(raw_payload: dict) -> dict:
        """앞 태스크 반환값을 인자로 받아 변환 (자동 XCom pull)"""
        orders = raw_payload.get("orders", [])
        total_amount = sum(o["amount"] for o in orders)
        avg_amount = total_amount / len(orders) if orders else 0
        print(f"🧹 [Transform] 총 매출: {total_amount:,}원, 평균 객단가: {avg_amount:,.0f}원")
        return {"total_amount": total_amount, "order_count": len(orders), "avg_amount": avg_amount}

    @task
    def load_to_dw(summary: dict):
        """최종 집계 데이터를 데이터 웨어하우스에 적재"""
        print(f"💾 [Load] Data Warehouse 적재 완료: {summary}")

    # 함수 호출 방식으로 XCom 데이터 흐름 및 의존성 자동 구성
    summary = transform_order_summary(validate_data(extract_order_data()))
    load_to_dw(summary)


dag = taskflow_etl_pipeline()


if __name__ == "__main__":
    print(f"✅ TaskFlow DAG 생성 완료: {dag.dag_id} (tasks={len(dag.tasks)})")
