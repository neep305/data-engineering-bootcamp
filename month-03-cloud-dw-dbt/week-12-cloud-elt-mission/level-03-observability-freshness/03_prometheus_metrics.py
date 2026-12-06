#!/usr/bin/env python3
"""
Week 12 - Level 3 - 실습 03: 관측 결과를 Prometheus 지표로 내보내기 (REAL prometheus_client)

01·02 의 결과(dbt 아티팩트 기반)를 Prometheus 표준 지표로 바꿉니다.
- 항상: metrics/week12_observability.prom 파일로 기록 (node_exporter textfile collector 형식)
- PUSHGATEWAY_URL 이 설정되면: 배치 작업 결과를 Pushgateway 로 push → Prometheus 가 수집 → Grafana 대시보드/알림
  (observability-stack/docker-compose.yml 로 Prometheus + Pushgateway + Grafana 를 띄울 수 있습니다.)

배치 작업은 Prometheus 가 scrape 할 때 이미 끝나 있으므로, 서버를 띄우는 대신 Pushgateway 로 "마지막 실행 결과"를 남기는 것이 표준 패턴입니다.
"""
import os
import sys
import time

from prometheus_client import CollectorRegistry, Gauge, push_to_gateway, write_to_textfile
from prometheus_client.parser import text_string_to_metric_families

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from obs_common import PROJECT_DIR  # noqa: E402

METRICS_FILE = os.path.join(PROJECT_DIR, "metrics", "week12_observability.prom")
JOB_NAME = "week12_cloud_elt_observability"
STATUS_CODE = {"pass": 0, "warn": 1, "error": 2, "runtime error": 3}


def build_registry(freshness_results, drift, contract_ok, scenario):
    registry = CollectorRegistry()
    age = Gauge("dbt_source_freshness_age_seconds", "원천 테이블 마지막 적재 후 경과 시간(초)",
                ["source_table"], registry=registry)
    status = Gauge("dbt_source_freshness_status", "dbt source freshness 판정 (0=pass, 1=warn, 2=error, 3=runtime error)",
                   ["source_table"], registry=registry)
    sla = Gauge("dbt_source_freshness_threshold_seconds", "sources.yml 에 선언된 freshness 임계값(초)",
                ["source_table", "level"], registry=registry)
    drift_g = Gauge("dbt_schema_drift_columns", "선언 스키마 대비 드리프트 컬럼 수",
                    ["source_table", "kind"], registry=registry)
    contract = Gauge("dbt_model_contract_ok", "모델 계약 빌드 성공 여부 (1=성공, 0=위반)", ["model"], registry=registry)
    last_run = Gauge("week12_observability_last_run_timestamp_seconds", "관측 작업 마지막 실행 시각(unix time)",
                     ["scenario"], registry=registry)

    for r in freshness_results:
        t = r["source_table"]
        age.labels(t).set(r["age_seconds"])
        status.labels(t).set(STATUS_CODE.get(r["status"], 3))
        sla.labels(t, "warn").set(r["warn_after_hours"] * 3600)
        sla.labels(t, "error").set(r["error_after_hours"] * 3600)
    for kind, cols in drift.items():
        drift_g.labels("raw.transactions", kind).set(len(cols))
    contract.labels("stg_transactions").set(1 if contract_ok else 0)
    last_run.labels(scenario).set(time.time())
    return registry


def export_metrics(freshness_results, drift, contract_ok, scenario):
    print("=" * 75)
    print("📈 [Prometheus] 관측 결과를 지표로 내보내기")
    print("=" * 75)
    registry = build_registry(freshness_results, drift, contract_ok, scenario)

    os.makedirs(os.path.dirname(METRICS_FILE), exist_ok=True)
    write_to_textfile(METRICS_FILE, registry)
    print(f"  💾 textfile 기록: {os.path.relpath(METRICS_FILE, PROJECT_DIR)}")

    # 기록한 파일을 공식 파서로 다시 읽어 핵심 지표를 보여줍니다 (형식이 올바른지도 함께 검증).
    with open(METRICS_FILE, encoding="utf-8") as f:
        samples = {(s.name, tuple(sorted(s.labels.items()))): s.value
                   for fam in text_string_to_metric_families(f.read()) for s in fam.samples}
    for (name, labels), value in sorted(samples.items()):
        if name.startswith(("dbt_source_freshness_status", "dbt_schema_drift_columns", "dbt_model_contract_ok")):
            label_txt = ",".join(f'{k}="{v}"' for k, v in labels)
            print(f"     {name}{{{label_txt}}} {value:g}")

    gateway = os.environ.get("PUSHGATEWAY_URL")
    if gateway:
        push_to_gateway(gateway, job=JOB_NAME, registry=registry)
        print(f"  🚀 Pushgateway 로 push 완료: {gateway} (job={JOB_NAME})")
    else:
        print("  ℹ️ PUSHGATEWAY_URL 미설정 → push 생략 (observability-stack 실행 후 http://localhost:9091 지정)")
    return samples


def main():
    # 단독 실행 시에는 run.py 와 같은 흐름으로 한 시나리오를 관측해 지표를 만듭니다.
    import importlib
    freshness = importlib.import_module("01_freshness_checker")
    schema = importlib.import_module("02_schema_drift_contract")
    scenario = sys.argv[1] if len(sys.argv) > 1 else "fresh"
    drift, contract_ok = schema.check_scenario(scenario)
    export_metrics(freshness.check_source_freshness(), drift, contract_ok, scenario)
    print("\n🎉 Level 3 - 03 실습 완료!")


if __name__ == "__main__":
    main()
