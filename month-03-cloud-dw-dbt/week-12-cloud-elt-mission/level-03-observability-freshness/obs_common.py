#!/usr/bin/env python3
"""
Week 12 - Level 3 공통 유틸: 원천 테이블 적재 시나리오 + 실제 dbt CLI 실행

- 원천 데이터는 로컬 DuckDB 파일(week12_observability.duckdb)의 raw.transactions 테이블에 적재합니다.
- _loaded_at 컬럼에 "몇 시간 전에 적재됐는지"를 넣어 정상/지연/중단 상황을 재현합니다.
  (시각은 DuckDB 의 now() 기준으로 계산하므로, dbt 가 보는 현재 시각과 같은 시계를 씁니다.)
"""
import csv
import json
import os
import shutil
import subprocess
import sys

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
DUCKDB_PATH = os.path.join(PROJECT_DIR, "week12_observability.duckdb")
RAW_CSV = os.path.join(PROJECT_DIR, "data", "raw_transactions.csv")
TARGET_DIR = os.path.join(PROJECT_DIR, "target")

# 시나리오: (적재 후 경과 시간, 스키마 드리프트 여부, 설명)
SCENARIOS = {
    "fresh":   (2,  False, "정상 수집 (2시간 전 적재)"),
    "delayed": (15, False, "수집 지연 (15시간 전 적재 → warn_after 12h 초과)"),
    "stale":   (30, False, "파이프라인 중단 (30시간 전 적재 → error_after 24h 초과)"),
    "drift":   (1,  True,  "원천 스키마 변경 (amount 가 문자열로 바뀌고 discount_code 컬럼 추가)"),
}


def load_raw(scenario: str):
    """시나리오에 맞춰 raw.transactions 를 새로 만듭니다 (이 레슨 전용 DuckDB 파일만 사용)."""
    import duckdb

    hours_ago, drift, desc = SCENARIOS[scenario]
    with open(RAW_CSV, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    con = duckdb.connect(DUCKDB_PATH)
    try:
        con.execute("CREATE SCHEMA IF NOT EXISTS raw")
        con.execute("DROP TABLE IF EXISTS raw.transactions")
        if drift:
            # 업스트림 팀이 예고 없이 스키마를 바꾼 상황: amount 가 '89,000' 같은 문자열로, 신규 컬럼 추가
            con.execute("""
                CREATE TABLE raw.transactions (
                    txn_id VARCHAR, user_id VARCHAR, amount VARCHAR, currency VARCHAR,
                    country VARCHAR, txn_timestamp TIMESTAMP, _loaded_at TIMESTAMPTZ,
                    discount_code VARCHAR)
            """)
            for r in rows:
                con.execute(
                    f"INSERT INTO raw.transactions VALUES (?, ?, ?, ?, ?, ?, now() - INTERVAL {hours_ago} HOUR, ?)",
                    [r["txn_id"], r["user_id"], f"{float(r['amount']):,.0f}", r["currency"], r["country"],
                     r["txn_timestamp"], "WELCOME10" if r["country"] == "KR" else None])
        else:
            con.execute("""
                CREATE TABLE raw.transactions (
                    txn_id VARCHAR, user_id VARCHAR, amount DOUBLE, currency VARCHAR,
                    country VARCHAR, txn_timestamp TIMESTAMP, _loaded_at TIMESTAMPTZ)
            """)
            for r in rows:
                con.execute(
                    f"INSERT INTO raw.transactions VALUES (?, ?, ?, ?, ?, ?, now() - INTERVAL {hours_ago} HOUR)",
                    [r["txn_id"], r["user_id"], float(r["amount"]), r["currency"], r["country"], r["txn_timestamp"]])
        n = con.execute("SELECT count(*) FROM raw.transactions").fetchone()[0]
    finally:
        con.close()  # dbt 가 같은 파일을 열 수 있도록 연결을 반드시 닫습니다.
    print(f"📥 [load] 시나리오 '{scenario}': {desc} → raw.transactions {n}행 적재")


def dbt_executable():
    """현재 파이썬 가상환경의 dbt 를 우선 사용하고, 없으면 PATH 에서 찾습니다."""
    local = os.path.join(os.path.dirname(sys.executable), "dbt")
    exe = local if os.path.exists(local) else shutil.which("dbt")
    if not exe:
        raise SystemExit("❌ dbt CLI 를 찾을 수 없습니다. `pip install -r requirements.txt` 를 먼저 실행하세요.")
    return exe


def run_dbt(args, check=True):
    """실제 dbt CLI 를 실행합니다. check=False 면 실패해도 결과를 돌려줍니다(실패 자체를 관측하기 위해)."""
    cmd = [dbt_executable()] + args + ["--profiles-dir", PROJECT_DIR, "--project-dir", PROJECT_DIR]
    print(f"$ dbt {' '.join(args)}")
    result = subprocess.run(cmd, cwd=PROJECT_DIR, capture_output=True, text=True)
    result.output = result.stdout + result.stderr
    if check and result.returncode != 0:
        print(result.output[-3000:], file=sys.stderr)
        raise SystemExit(f"dbt {' '.join(args)} 실패 (exit {result.returncode})")
    return result


def read_artifact(name: str) -> dict:
    """dbt 가 target/ 에 남긴 JSON 아티팩트(sources.json, run_results.json, manifest.json)를 읽습니다."""
    with open(os.path.join(TARGET_DIR, name), encoding="utf-8") as f:
        return json.load(f)
