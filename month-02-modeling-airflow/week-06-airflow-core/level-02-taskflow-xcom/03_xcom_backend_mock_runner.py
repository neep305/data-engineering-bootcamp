#!/usr/bin/env python3
"""
Week 06 - Level 2 - 실습 03: Custom XCom Backend (대용량 데이터 XCom 안티패턴 극복)

대용량 데이터를 XCom으로 넘기면 메타 DB의 xcom 테이블이 비대해져 병목이 발생합니다.
실제 해법은 `airflow.models.xcom.BaseXCom` 을 상속한 **커스텀 XCom 백엔드**를 만들어
값 자체는 외부 스토리지(S3/GCS/로컬 디스크)에 저장하고 XCom에는 포인터 URI만 남기는 것입니다.

활성화 방법 (둘 중 하나):
  export AIRFLOW__CORE__XCOM_BACKEND=03_xcom_backend_mock_runner.LocalFileXComBackend
  # 또는 airflow.cfg 의 [core] xcom_backend 설정

검증:
  airflow dags test large_payload_xcom_demo 2026-08-30
"""
import json
import os
import uuid
from datetime import datetime, timedelta
from typing import Any

from airflow import DAG
from airflow.models.xcom import BaseXCom
from airflow.operators.python import PythonOperator


class LocalFileXComBackend(BaseXCom):
    """값을 로컬 디스크(실무에서는 S3/GCS)에 저장하고 XCom에는 포인터 URI만 직렬화하는 실제 백엔드."""

    STORAGE_DIR = os.environ.get("XCOM_BACKEND_DIR", "/tmp/airflow_custom_xcom_storage")

    @staticmethod
    def serialize_value(value: Any, **kwargs) -> Any:
        # 소형 스칼라는 그대로, 대형/컬렉션 값만 외부 스토리지로 offload
        if isinstance(value, (list, dict)) and len(str(value)) > 1024:
            os.makedirs(LocalFileXComBackend.STORAGE_DIR, exist_ok=True)
            file_id = f"xcom_{uuid.uuid4().hex}.json"
            path = os.path.join(LocalFileXComBackend.STORAGE_DIR, file_id)
            with open(path, "w", encoding="utf-8") as f:
                json.dump(value, f)
            pointer = f"s3://my-airflow-xcom-bucket/{file_id}"
            print(f"📦 [Custom Backend] {len(str(value))} bytes → 외부 저장 후 포인터만 XCom 저장: {pointer}")
            value = {"__xcom_pointer__": pointer, "__local__": path}
        return BaseXCom.serialize_value(value)

    @staticmethod
    def deserialize_value(result) -> Any:
        value = BaseXCom.deserialize_value(result)
        if isinstance(value, dict) and "__xcom_pointer__" in value:
            with open(value["__local__"], "r", encoding="utf-8") as f:
                data = json.load(f)
            print(f"📖 [Custom Backend] 포인터에서 원본 복원 완료 ({len(data)}건)")
            return data
        return value


default_args = {"owner": "data_engineer", "retries": 1, "retry_delay": timedelta(minutes=1)}


def produce_large_payload(**context):
    large = [{"id": i, "payload": f"record_{i}" * 10} for i in range(10000)]
    print(f"⚠️ {len(large):,}건 대용량 데이터를 XCom으로 전달 (커스텀 백엔드가 자동 offload)")
    return large


def consume_large_payload(**context):
    data = context["ti"].xcom_pull(task_ids="produce")
    print(f"✅ 복원 검증: {len(data):,}건 수신, 첫 레코드={data[0]}")


with DAG(
    dag_id="large_payload_xcom_demo",
    default_args=default_args,
    description="Custom XCom Backend 로 대용량 데이터 offload",
    schedule="@daily",
    start_date=datetime(2026, 8, 1),
    catchup=False,
    tags=["level2", "xcom", "backend"],
) as dag:

    produce = PythonOperator(task_id="produce", python_callable=produce_large_payload)
    consume = PythonOperator(task_id="consume", python_callable=consume_large_payload)

    produce >> consume


if __name__ == "__main__":
    print(f"✅ DAG 생성 완료: {dag.dag_id}")
    print(f"   커스텀 백엔드 클래스: {LocalFileXComBackend.__module__}.{LocalFileXComBackend.__name__}")
