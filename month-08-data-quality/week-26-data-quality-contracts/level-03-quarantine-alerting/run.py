#!/usr/bin/env python3
"""
Week 26 - Level 3: 격리 · 알림 · 재처리 러너

매 실행마다 이 레벨의 DuckDB 파일과 알림 아웃박스를 새로 만듭니다 (이 폴더 안의 학습용 파일만 삭제).
"""
import importlib
import os
import sys
from pathlib import Path

LEVEL_DIR = Path(__file__).resolve().parent


def main():
    sys.path.append(str(LEVEL_DIR))
    for scratch in ("week26_l3.duckdb", "week26_l3.duckdb.wal", "alerts_outbox.jsonl"):
        (LEVEL_DIR / scratch).unlink(missing_ok=True)
    importlib.import_module("01_quarantine_router").main()
    print()
    importlib.import_module("02_alert_policy").main()
    print()
    importlib.import_module("03_quarantine_replay").main()
    print("\n🎉 Week 26 - Level 3 실습 완료!")


if __name__ == "__main__":
    main()
