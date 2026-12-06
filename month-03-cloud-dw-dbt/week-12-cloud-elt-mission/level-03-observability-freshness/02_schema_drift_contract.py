#!/usr/bin/env python3
"""
Week 12 - Level 3 - 실습 02: 스키마 드리프트 감지 + dbt 모델 계약(Model Contract)으로 차단 (REAL dbt CLI)

두 겹으로 스키마 변경을 잡아냅니다.
1) 감지(Observability): dbt 가 만든 manifest.json 의 원천 선언 컬럼(models/sources.yml)과
   실제 DuckDB 카탈로그(information_schema.columns)를 비교해 누락/신규/타입 불일치 컬럼을 보고합니다.
2) 차단(Contract): models/staging/schema.yml 의 `contract: enforced: true` 때문에
   `dbt build` 가 타입이 바뀐 데이터로 stg_transactions 를 만들지 못하고 실패합니다.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from obs_common import DUCKDB_PATH, load_raw, read_artifact, run_dbt  # noqa: E402


def declared_source_schema(source="raw", table="transactions"):
    """manifest.json 에서 sources.yml 에 선언된 컬럼과 타입을 읽습니다."""
    node = read_artifact("manifest.json")["sources"][f"source.cloud_elt_observability.{source}.{table}"]
    return {name: (col.get("data_type") or "").upper() for name, col in node["columns"].items()}


def actual_table_schema(schema="raw", table="transactions"):
    """DuckDB 카탈로그에서 실제 컬럼과 타입을 조회합니다."""
    import duckdb
    con = duckdb.connect(DUCKDB_PATH, read_only=True)
    try:
        rows = con.execute(
            "SELECT column_name, data_type FROM information_schema.columns "
            "WHERE table_schema = ? AND table_name = ? ORDER BY ordinal_position", [schema, table]).fetchall()
    finally:
        con.close()
    return {name: dtype.upper() for name, dtype in rows}


def detect_schema_drift(expected_schema: dict, incoming_schema: dict):
    print("=" * 75)
    print("🛰️ [Data Observability] 스키마 드리프트(Schema Drift) 및 이상 컬럼 감지")
    print("=" * 75)

    missing_cols = sorted(set(expected_schema) - set(incoming_schema))
    new_cols = sorted(set(incoming_schema) - set(expected_schema))
    type_mismatches = sorted(
        f"{c}: {expected_schema[c]} -> {incoming_schema[c]}"
        for c in set(expected_schema) & set(incoming_schema) if expected_schema[c] != incoming_schema[c])

    if missing_cols:
        print(f"  🚨 [CRITICAL DRIFT] 필수 컬럼 누락: {missing_cols}")
    if new_cols:
        print(f"  ✨ [NEW COLUMN] 신규 컬럼 감지: {new_cols}")
    if type_mismatches:
        print(f"  ⚠️ [TYPE MISMATCH] 데이터 타입 불일치: {type_mismatches}")
    if not (missing_cols or new_cols or type_mismatches):
        print("  🟢 [NORMAL] 스키마 무결성 일치 확인 완료")
    return {"missing": missing_cols, "new": new_cols, "type_mismatch": type_mismatches}


def build_with_contract():
    """실제 `dbt build` (모델 + 데이터 테스트). 계약 위반이면 실패를 그대로 관측합니다."""
    result = run_dbt(["build", "--select", "stg_transactions"], check=False)
    ok = result.returncode == 0
    if ok:
        print("  🟢 [CONTRACT OK] stg_transactions 빌드 + 데이터 테스트 통과")
    else:
        reason = [ln.strip() for ln in result.output.splitlines()
                  if "contract" in ln.lower() or "data type mismatch" in ln.lower() or "| " in ln]
        print("  🛑 [CONTRACT VIOLATION] dbt 가 stg_transactions 빌드를 거부했습니다:")
        for ln in reason[:8]:
            print(f"     {ln}")
    return ok


def check_scenario(scenario):
    load_raw(scenario)
    run_dbt(["parse"])  # manifest.json 생성 (sources.yml 선언 읽기)
    drift = detect_schema_drift(declared_source_schema(), actual_table_schema())
    contract_ok = build_with_contract()
    return drift, contract_ok


def main():
    print("\n--- [시나리오: fresh — 원천 스키마 정상] ---")
    drift, ok = check_scenario("fresh")
    assert not any(drift.values()) and ok, "정상 스키마에서는 드리프트가 없고 빌드가 통과해야 합니다."

    print("\n--- [시나리오: drift — 업스트림이 예고 없이 스키마 변경] ---")
    drift, ok = check_scenario("drift")
    assert drift["new"] == ["discount_code"] and drift["type_mismatch"], drift
    assert not ok, "amount 타입이 바뀌었으므로 모델 계약이 빌드를 막아야 합니다."
    print("\n🎉 Level 3 - 02 실습 완료!")


if __name__ == "__main__":
    main()
