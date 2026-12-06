#!/usr/bin/env python3
"""
Week 12 - Level 3: Freshness & Observability 통합 실행 러너 (REAL dbt + Prometheus 지표)

    python run.py                    # 4개 시나리오 전체 실행 + 기대 판정 자동 검증
    python run.py --scenario stale   # 한 시나리오만 실행하고 그 상태를 지표로 남김 (Grafana 로 볼 때)

시나리오: fresh(정상) · delayed(12h 초과 warn) · stale(24h 초과 error) · drift(스키마 변경)
"""
import argparse
import importlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from obs_common import SCENARIOS  # noqa: E402

# 시나리오별 기대 결과: (freshness 판정, 드리프트 감지 여부, 모델 계약 통과 여부)
EXPECTED = {
    "fresh":   ("pass", False, True),
    "delayed": ("warn", False, True),
    "stale":   ("error", False, True),
    "drift":   ("pass", True, False),
}


def observe(scenario, freshness, schema, metrics):
    print("\n" + "#" * 75)
    print(f"# 시나리오: {scenario} — {SCENARIOS[scenario][2]}")
    print("#" * 75)
    drift, contract_ok = schema.check_scenario(scenario)     # 적재 → 드리프트 감지 → dbt build(계약)
    fresh = freshness.check_source_freshness()                # dbt source freshness
    metrics.export_metrics(fresh, drift, contract_ok, scenario)
    return fresh[0]["status"], any(drift.values()), contract_ok


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--scenario", choices=list(SCENARIOS), help="한 시나리오만 실행")
    args = parser.parse_args()

    freshness = importlib.import_module("01_freshness_checker")
    schema = importlib.import_module("02_schema_drift_contract")
    metrics = importlib.import_module("03_prometheus_metrics")

    print("=" * 75)
    print("🚀 [Week 12 Level 3] Data Freshness & Schema Observability Runner (dbt + Prometheus)")
    print("=" * 75)

    scenarios = [args.scenario] if args.scenario else list(EXPECTED)
    summary = []
    for s in scenarios:
        got = observe(s, freshness, schema, metrics)
        summary.append((s, got, got == EXPECTED[s]))

    print("\n" + "=" * 75)
    print("📋 시나리오 요약 (freshness 판정 / 드리프트 감지 / 모델 계약)")
    for s, (status, drifted, ok), matched in summary:
        print(f"  {'✅' if matched else '❌'} {s:8s} → {status:5s} / {'감지' if drifted else '없음'} / {'통과' if ok else '위반'}")
    if not all(m for *_, m in summary):
        raise SystemExit("❌ 기대와 다른 결과가 있습니다. sources.yml 임계값이나 모델을 수정했다면 의도한 변화인지 확인하세요.")
    print("\n🎉 Week 12 - Level 3 실습 완료!")


if __name__ == "__main__":
    main()
