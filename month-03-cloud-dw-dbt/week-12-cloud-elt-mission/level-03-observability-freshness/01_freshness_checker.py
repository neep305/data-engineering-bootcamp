#!/usr/bin/env python3
"""
Week 12 - Level 3 - 실습 01: dbt Source Freshness (원천 데이터 최신성 감시, REAL dbt CLI)

신선도 계산을 파이썬으로 재구현하지 않고 실제 `dbt source freshness` 를 실행합니다.
- SLA 는 models/sources.yml 의 freshness(warn_after 12h / error_after 24h)에 선언되어 있습니다.
- dbt 는 DuckDB 에서 max(_loaded_at) 과 현재 시각을 조회해 pass / warn / error 를 판정하고,
  결과를 target/sources.json 아티팩트로 남깁니다. 이 파일은 03_prometheus_metrics.py 가 지표로 바꿉니다.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from obs_common import load_raw, read_artifact, run_dbt  # noqa: E402

STATUS_ICON = {"pass": "🟢 [PASS]", "warn": "⚠️ [WARN]", "error": "🚨 [ERROR]", "runtime error": "💥 [RUNTIME ERROR]"}


def check_source_freshness():
    """실제 `dbt source freshness` 를 실행하고 테이블별 결과 목록을 돌려줍니다."""
    print("=" * 75)
    print("🕒 [dbt source freshness] 원천 데이터 도착 신선도 검사")
    print("=" * 75)
    # error 판정이면 dbt 가 exit 1 로 끝나므로 check=False 로 실행하고 아티팩트로 판정합니다.
    result = run_dbt(["source", "freshness"], check=False)
    print(f"   (dbt 종료 코드: {result.returncode} — error 판정이면 1, pass/warn 이면 0)")

    results = []
    for r in read_artifact("sources.json")["results"]:
        source_table = r["unique_id"].split(".", 2)[-1]          # 예: raw.transactions
        crit = r.get("criteria", {})
        age_h = r["max_loaded_at_time_ago_in_s"] / 3600.0
        print(f"📌 {source_table}: 가장 최근 적재 시각 = {r['max_loaded_at']}")
        print(f"⌛ 데이터 경과 시간 (Age) = {age_h:.1f} 시간 "
              f"(warn_after {crit['warn_after']['count']}h / error_after {crit['error_after']['count']}h)")
        print(f"  {STATUS_ICON.get(r['status'], r['status'])} dbt 판정: {r['status']}")
        results.append({"source_table": source_table, "status": r["status"], "age_seconds": r["max_loaded_at_time_ago_in_s"],
                        "warn_after_hours": crit["warn_after"]["count"], "error_after_hours": crit["error_after"]["count"]})
    return results


def main():
    expected = {"fresh": "pass", "delayed": "warn", "stale": "error"}
    for scenario, want in expected.items():
        print(f"\n--- [시나리오: {scenario}] ---")
        load_raw(scenario)
        got = check_source_freshness()[0]["status"]
        assert got == want, f"'{scenario}' 시나리오의 기대 판정은 {want} 인데 dbt 결과는 {got} 입니다."

    print("\n🎉 Level 3 - 01 실습 완료!")


if __name__ == "__main__":
    main()
