#!/usr/bin/env python3
"""
Week 06 - Level 4 - 실습 02: on_failure_callback 및 SLA Miss 알림 웹훅 시뮬레이터
"""
import json
from datetime import datetime

def slack_alert_on_failure(context: dict):
    """태스크 실패 시 호출되는 표준 콜백 핸들러"""
    dag_id = context.get("dag_id")
    task_id = context.get("task_id")
    logical_date = context.get("logical_date")
    error_msg = context.get("exception")
    log_url = f"http://airflow.corp.net/dags/{dag_id}/grid?task_id={task_id}"

    slack_payload = {
        "channel": "#de-alerts",
        "username": "Airflow Pipeline Bot",
        "attachments": [
            {
                "color": "#FF0000",
                "title": f"🚨 [Pipeline Alert] 태스크 실패: {dag_id}.{task_id}",
                "fields": [
                    {"title": "기준 일자 (Logical Date)", "value": str(logical_date), "short": True},
                    {"title": "발생 시각", "value": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "short": True},
                    {"title": "에러 원인", "value": f"`{error_msg}`", "short": False},
                    {"title": "로그 확인 URL", "value": f"<{log_url}|View Task Log>", "short": False}
                ]
            }
        ]
    }

    print("\n📡 [Slack Webhook] 슬랙 알림 발송 시뮬레이션 (JSON Payload):")
    print(json.dumps(slack_payload, indent=2, ensure_ascii=False))

def simulate_failing_task():
    print("=" * 70)
    print("🚀 [Failure Callback] 파이프라인 장애 감지 및 알림 콜백 실습")
    print("=" * 70)

    try:
        print("⏳ 'load_to_redshift' 태스크 실행 중...")
        raise TimeoutError("DB Lock Timeout: Redshift 클러스터 응답 시간 초과 (300s)")
    except Exception as ex:
        print("❌ 태스크 실행 실패!")
        mock_context = {
            "dag_id": "daily_sales_mart_sync",
            "task_id": "load_to_redshift",
            "logical_date": "2026-08-30",
            "exception": str(ex)
        }
        slack_alert_on_failure(mock_context)

    print("\n🎉 Level 4 - 02 실습 완료!")

if __name__ == "__main__":
    simulate_failing_task()
