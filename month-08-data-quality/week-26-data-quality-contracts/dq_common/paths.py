"""Week 26 경로 상수."""
from pathlib import Path

WEEK_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = WEEK_DIR / "data"
CLEAN_BATCH = DATA_DIR / "orders_2026-11-01_clean.csv"
DIRTY_BATCH = DATA_DIR / "orders_2026-11-02_dirty.csv"
DRIFT_BATCH = DATA_DIR / "orders_2026-11-03_schema_drift.csv"
