#!/usr/bin/env python3
"""
Week 07 - Level 3 - 실습 01: YAML 기반 Dynamic DAG Factory

단일 팩토리 코드가 pipeline_configs.yaml 을 읽어 파이프라인마다 실제 DAG 객체를 만들고
globals()[dag_id] = DAG(...) 로 모듈 전역에 등록합니다. Airflow 스케줄러/DagBag 는
모듈의 전역 네임스페이스에서 DAG 객체를 수집하므로, 이 방식으로 수십 개 DAG 를
복사-붙여넣기 없이 대량 생성할 수 있습니다.

⚠️ 파싱은 매우 자주 일어나므로 팩토리 안에서는 외부 DB/REST 호출 없이 로컬 YAML 만 읽습니다.

검증 (YAML 의 파이프라인 수만큼 DAG 가 등록됨):
  airflow dags list | grep _pipeline
"""
import os
from datetime import datetime, timedelta

import yaml

from airflow import DAG
from airflow.operators.empty import EmptyOperator
from airflow.operators.python import PythonOperator

CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pipeline_configs.yaml")

DEFAULT_ARGS = {"owner": "data_platform", "retries": 1, "retry_delay": timedelta(minutes=2)}


def _load_configs(path: str) -> list:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f).get("pipelines", [])


def _make_extract(source_table):
    def _extract(**context):
        print(f"📥 [Extract] {source_table} 에서 데이터 추출")
    return _extract


def _make_load(target_table):
    def _load(**context):
        print(f"💾 [Load] {target_table} 에 적재")
    return _load


def build_dag(cfg: dict) -> DAG:
    dag = DAG(
        dag_id=cfg["dag_id"],
        default_args={**DEFAULT_ARGS, "owner": cfg.get("owner", "data_platform")},
        description=f"[factory] {cfg['source_table']} → {cfg['target_table']}",
        schedule=cfg["schedule"],
        start_date=datetime(2026, 8, 1),
        catchup=False,
        tags=["level3", "dynamic", "factory"],
    )
    with dag:
        start = EmptyOperator(task_id="start")
        extract = PythonOperator(task_id="extract", python_callable=_make_extract(cfg["source_table"]))
        transform = EmptyOperator(task_id="transform")
        load = PythonOperator(task_id="load", python_callable=_make_load(cfg["target_table"]))
        start >> extract >> transform >> load
    return dag


# 모든 파이프라인 설정을 순회하며 전역 네임스페이스에 DAG 객체 등록 (DagBag 이 수집)
for _cfg in _load_configs(CONFIG_PATH):
    globals()[_cfg["dag_id"]] = build_dag(_cfg)


if __name__ == "__main__":
    dags = [k for k, v in globals().items() if isinstance(v, DAG)]
    print(f"✅ YAML 팩토리로 생성된 DAG {len(dags)}개: {dags}")
