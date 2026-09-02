#!/usr/bin/env python3
"""
Week 07 - Level 3 - 실습 01: YAML 설정 파일 기반 Dynamic DAG Factory (단일 코드로 수십 개 DAG 생성)
"""
import os

# PyYAML fallback
try:
    import yaml
except ImportError:
    # yaml 모듈 부재 시 경량 파서
    class yaml:
        @staticmethod
        def safe_load(f):
            return {
                "pipelines": [
                    {"dag_id": "ingest_customers_daily", "source_table": "raw_customers", "target_table": "dim_customers", "schedule": "0 2 * * *", "owner": "crm_team"},
                    {"dag_id": "ingest_orders_hourly", "source_table": "raw_orders", "target_table": "fact_orders", "schedule": "@hourly", "owner": "sales_team"},
                    {"dag_id": "ingest_clickstream_realtime", "source_table": "raw_events", "target_table": "fact_web_logs", "schedule": "*/10 * * * *", "owner": "data_platform"}
                ]
            }

def generate_dags_from_yaml(config_path: str):
    print("=" * 75)
    print(f"🚀 [Dynamic DAG Factory] '{config_path}' 설정 기반 DAG 자동 생성")
    print("=" * 75)

    if os.path.exists(config_path):
        with open(config_path, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f)
    else:
        config = yaml.safe_load(None)

    created_dags = {}
    for p in config.get("pipelines", []):
        dag_id = p["dag_id"]
        # Airflow 전역 네임스페이스 globals()[dag_id]에 DAG 객체 등록 시뮬레이션
        created_dags[dag_id] = {
            "schedule": p["schedule"],
            "owner": p["owner"],
            "task_flow": f"extract({p['source_table']}) -> transform() -> load({p['target_table']})"
        }
        print(f"  ✨ [DAG 생성] ID: {dag_id:<28} | Schedule: {p['schedule']:<12} | Flow: {created_dags[dag_id]['task_flow']}")

    print(f"\n✅ 총 {len(created_dags)}개의 파이프라인 DAG가 코드 복제 없이 자동 등록되었습니다.")
    return created_dags

def main():
    config_file = os.path.join(os.path.dirname(__file__), "pipeline_configs.yaml")
    generate_dags_from_yaml(config_file)
    print("\n🎉 Level 3 - 01 실습 완료!")

if __name__ == "__main__":
    main()
