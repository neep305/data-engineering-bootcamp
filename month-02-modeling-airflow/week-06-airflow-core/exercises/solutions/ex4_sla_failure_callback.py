#!/usr/bin/env python3
"""
Week 06 - Level 4 - 실습 02: 프로덕션 안전장치 (retries / SLA / timeout / callback)

[Week 06 Level 4 과제 정답] Slack 알림에 실행 소요 시간(duration) 필드를 신뢰성 있게 채우기

실제 DAG 객체에 프로덕션 필수 안전 설정을 모두 지정합니다:
  - retries / retry_delay      : 일시적 오류 자동 재시도
  - execution_timeout          : 무한 hang 방지 (태스크 강제 종료)
  - sla                        : 기대 완료 시간 초과 시 SLA Miss 콜백
  - max_active_runs            : 동시 DagRun 폭주 방지
  - on_failure_callback        : 실패 시 Slack 웹훅 페이로드 구성/발송

검증 (실패 콜백이 실제로 호출되어 Slack 페이로드가 로그에 출력됨):
  airflow tasks test production_safety_demo always_fails 2026-08-30
"""
import json
from datetime import datetime, timedelta

from airflow import DAG
from airflow.exceptions import AirflowException
from airflow.operators.python import PythonOperator
from airflow.utils import timezone


def compute_duration_seconds(ti):
    """실패 콜백 시점에는 ti.duration 이 아직 None 인 경우가 많으므로 start_date 기준으로 직접 계산."""
    if getattr(ti, "duration", None) is not None:
        return round(float(ti.duration), 1)
    start = getattr(ti, "start_date", None)
    if start is None:
        return None
    end = getattr(ti, "end_date", None) or timezone.utcnow()
    return round((end - start).total_seconds(), 1)


def slack_alert_on_failure(context):
    """태스크 실패 시 호출되는 표준 콜백. 실무에서는 SlackWebhookHook 으로 실제 발송."""
    ti = context["task_instance"]
    duration = compute_duration_seconds(ti)
    payload = {
        "channel": "#de-alerts",
        "username": "Airflow Pipeline Bot",
        "attachments": [
            {
                "color": "#FF0000",
                "title": f"🚨 태스크 실패: {ti.dag_id}.{ti.task_id}",
                "fields": [
                    {"title": "Logical Date", "value": str(context.get("ds")), "short": True},
                    {"title": "Try", "value": f"{ti.try_number}", "short": True},
                    {"title": "Duration(s)", "value": f"{duration:.1f}" if duration is not None else "unknown", "short": True},
                    {"title": "Exception", "value": f"`{context.get('exception')}`", "short": False},
                    {"title": "Log URL", "value": str(ti.log_url), "short": False},
                ],
            }
        ],
    }
    print("📡 [Slack Webhook Payload]\n" + json.dumps(payload, indent=2, ensure_ascii=False))
    return payload


default_args = {
    "owner": "de_lead",
    "retries": 2,
    "retry_delay": timedelta(minutes=2),
    "execution_timeout": timedelta(minutes=30),  # 태스크 30분 초과 시 강제 종료
    "sla": timedelta(hours=1),  # 1시간 내 완료 기대, 초과 시 SLA Miss
    "on_failure_callback": slack_alert_on_failure,
}


def load_to_redshift(**context):
    raise AirflowException("DB Lock Timeout: Redshift 클러스터 응답 시간 초과 (300s)")


with DAG(
    dag_id="production_safety_demo",
    default_args=default_args,
    description="retries/SLA/timeout/callback 프로덕션 안전 설정",
    schedule="0 3 * * *",
    start_date=datetime(2026, 8, 1),
    catchup=False,
    max_active_runs=1,
    tags=["level4", "production", "alerting"],
) as dag:

    PythonOperator(task_id="always_fails", python_callable=load_to_redshift)


if __name__ == "__main__":
    print(f"✅ DAG 생성 완료: {dag.dag_id}")
    print(f"   retries={dag.default_args['retries']}, execution_timeout={dag.default_args['execution_timeout']}, "
          f"sla={dag.default_args['sla']}, max_active_runs={dag.max_active_runs}")
